import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pupil_apriltags import Detector

# =========================
# 参数
# =========================
VIDEO_PATH = "7.mp4"
TAG_FAMILY = "tag36h11"
TARGET_TAG_ID = 1
TAG_SIZE_MM = 87.0

# 选一个真正空载、静止、清晰的帧
ZERO_FRAME_INDEX = 30

SHOW_VIDEO = True
OUTPUT_CSV = "apriltag_displacement_center_only.csv"
OUTPUT_PLOT = "apriltag_displacement_center_only.png"
SMOOTH_WINDOW = 7

# =========================
# 初始化
# =========================
detector = Detector(
    families=TAG_FAMILY,
    nthreads=1,
    quad_decimate=1.0,
    quad_sigma=0.0,
    refine_edges=1,
    decode_sharpening=0.25,
    debug=0
)

cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    raise RuntimeError(f"无法打开视频文件: {VIDEO_PATH}")

fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print(f"视频已打开: {VIDEO_PATH}")
print(f"FPS: {fps}")
print(f"总帧数: {frame_count}")

records = []

zero_center = None
fixed_scale_mm_per_px = None

frame_idx = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    tags = detector.detect(gray)

    found = False
    center_pt = None
    corner_pts = None
    avg_edge_px = None
    disp_center_y_mm = None
    disp_center_y_px = None

    for tag in tags:
        if tag.tag_id == TARGET_TAG_ID:
            found = True

            # 中心点
            center_pt = np.array(tag.center, dtype=np.float32)

            # corners 正常识别时通常会有；这里做保护
            if hasattr(tag, "corners") and tag.corners is not None:
                corner_pts = np.array(tag.corners, dtype=np.float32)
                if corner_pts.shape == (4, 2):
                    edge_lengths = [
                        np.linalg.norm(corner_pts[1] - corner_pts[0]),
                        np.linalg.norm(corner_pts[2] - corner_pts[1]),
                        np.linalg.norm(corner_pts[3] - corner_pts[2]),
                        np.linalg.norm(corner_pts[0] - corner_pts[3]),
                    ]
                    avg_edge_px = float(np.mean(edge_lengths))

            # 只在零点帧设置零点和固定比例尺
            if frame_idx == ZERO_FRAME_INDEX:
                zero_center = center_pt.copy()

                # 优先用角点算比例尺
                if avg_edge_px is not None and avg_edge_px > 0:
                    fixed_scale_mm_per_px = TAG_SIZE_MM / avg_edge_px

                print(f"零点已设置在第 {frame_idx} 帧")
                print(f"固定比例尺 = {fixed_scale_mm_per_px}")

            # 计算中心点位移
            if zero_center is not None:
                disp_center_y_px = float(center_pt[1] - zero_center[1])

                if fixed_scale_mm_per_px is not None:
                    disp_center_y_mm = disp_center_y_px * fixed_scale_mm_per_px

            # 显示
            if SHOW_VIDEO:
                # 有 corners 就画边框，没有也不报错
                if corner_pts is not None and corner_pts.shape == (4, 2):
                    pts_int = corner_pts.astype(int)
                    for i in range(4):
                        cv2.circle(frame, tuple(pts_int[i]), 4, (0, 0, 255), -1)
                        cv2.putText(
                            frame, f"P{i+1}",
                            tuple(pts_int[i] + np.array([5, -5])),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1
                        )
                    for i in range(4):
                        p1 = tuple(pts_int[i])
                        p2 = tuple(pts_int[(i + 1) % 4])
                        cv2.line(frame, p1, p2, (0, 255, 0), 2)

                center_int = tuple(center_pt.astype(int))
                cv2.circle(frame, center_int, 5, (255, 0, 0), -1)

                cv2.putText(frame, f"Frame: {frame_idx}", (20, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Tag ID: {TARGET_TAG_ID}", (20, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                if fixed_scale_mm_per_px is not None:
                    cv2.putText(frame, f"Fixed Scale: {fixed_scale_mm_per_px:.4f} mm/px", (20, 90),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

                if disp_center_y_px is not None:
                    cv2.putText(frame, f"Center Y Disp(px): {disp_center_y_px:.2f}", (20, 120),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

                if disp_center_y_mm is not None:
                    cv2.putText(frame, f"Center Y Disp(mm): {disp_center_y_mm:.2f}", (20, 150),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 255), 2)

                cv2.imshow("AprilTag center tracking", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break

            # 记录这一帧
            time_sec = frame_idx / fps if fps > 0 else None
            row = {
                "frame": frame_idx,
                "time_sec": time_sec,
                "found": True,
                "center_x_px": float(center_pt[0]),
                "center_y_px": float(center_pt[1]),
                "avg_edge_px": avg_edge_px,
                "scale_mm_per_px": fixed_scale_mm_per_px,
                "disp_center_y_px": disp_center_y_px,
                "disp_center_y_mm": disp_center_y_mm,
            }

            # corners 有就记录，没有就留空
            if corner_pts is not None and corner_pts.shape == (4, 2):
                for i in range(4):
                    row[f"p{i+1}_x_px"] = float(corner_pts[i, 0])
                    row[f"p{i+1}_y_px"] = float(corner_pts[i, 1])
            else:
                for i in range(4):
                    row[f"p{i+1}_x_px"] = None
                    row[f"p{i+1}_y_px"] = None

            records.append(row)
            break

    if not found:
        time_sec = frame_idx / fps if fps > 0 else None
        records.append({
            "frame": frame_idx,
            "time_sec": time_sec,
            "found": False,
            "center_x_px": None,
            "center_y_px": None,
            "avg_edge_px": None,
            "scale_mm_per_px": fixed_scale_mm_per_px,
            "disp_center_y_px": None,
            "disp_center_y_mm": None,
            "p1_x_px": None, "p1_y_px": None,
            "p2_x_px": None, "p2_y_px": None,
            "p3_x_px": None, "p3_y_px": None,
            "p4_x_px": None, "p4_y_px": None,
        })

        if SHOW_VIDEO:
            cv2.putText(frame, "Target AprilTag not found", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            cv2.imshow("AprilTag center tracking", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

    frame_idx += 1

cap.release()
cv2.destroyAllWindows()

# =========================
# 保存 CSV
# =========================
df = pd.DataFrame(records)

# 中心点位移平滑
if "disp_center_y_mm" in df.columns:
    df["disp_center_y_mm_smooth"] = df["disp_center_y_mm"].rolling(
        window=SMOOTH_WINDOW, center=True, min_periods=1
    ).mean()

# 额外给一个插值列：把中间识别失败的空值做线性插值，方便画连续曲线
if "disp_center_y_mm" in df.columns:
    df["disp_center_y_mm_interp"] = df["disp_center_y_mm"].interpolate(
        method="linear", limit_direction="both"
    )
    df["disp_center_y_mm_interp_smooth"] = df["disp_center_y_mm_interp"].rolling(
        window=SMOOTH_WINDOW, center=True, min_periods=1
    ).mean()

df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
print(f"结果已保存到 {OUTPUT_CSV}")

# =========================
# 画图
# =========================
plt.figure(figsize=(10, 5))

valid_raw = df[df["disp_center_y_mm"].notna()].copy()
if len(valid_raw) > 0:
    plt.plot(valid_raw["time_sec"], valid_raw["disp_center_y_mm"],
             alpha=0.35, label="Center displacement (raw)")

if "disp_center_y_mm_smooth" in df.columns:
    valid_smooth = df[df["disp_center_y_mm_smooth"].notna()].copy()
    if len(valid_smooth) > 0:
        plt.plot(valid_smooth["time_sec"], valid_smooth["disp_center_y_mm_smooth"],
                 linewidth=2, label="Center displacement (smooth)")

if "disp_center_y_mm_interp_smooth" in df.columns:
    plt.plot(df["time_sec"], df["disp_center_y_mm_interp_smooth"],
             linewidth=2, alpha=0.9, label="Center displacement (interp+smooth)")

plt.xlabel("Time (s)")
plt.ylabel("Vertical displacement (mm)")
plt.title("Bridge midspan displacement from AprilTag center")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_PLOT, dpi=200)
plt.show()

print(f"曲线图已保存到 {OUTPUT_PLOT}")