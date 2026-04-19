
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""摄像头自动标定 - 检测到标定板自动采集并标定"""
import cv2
import numpy as np
import glob
import os
import sys
import time

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, errors='replace')

CHESSBOARD_SIZE = (7, 9)
SQUARE_SIZE = 0.025

objp = np.zeros((CHESSBOARD_SIZE[0] * CHESSBOARD_SIZE[1], 3), np.float32)
objp[:, :2] = np.mgrid[0:CHESSBOARD_SIZE[0], 0:CHESSBOARD_SIZE[1]].T.reshape(-1, 2)
objp *= SQUARE_SIZE

def auto_calibrate(cam_id, save_dir, n_images=20, timeout=120):
    print(f"\n{'='*60}")
    print(f"Auto-Calibrating Camera {cam_id}")
    print(f"{'='*60}")
    print(f"Target: {n_images} images, timeout: {timeout}s")
    print(f"Place the calibration board in front of camera {cam_id}")
    print(f"System will auto-capture when pattern is detected")
    print(f"Press Ctrl+C to stop early")
    print()

    os.makedirs(save_dir, exist_ok=True)

    cap = cv2.VideoCapture(cam_id, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        print(f"[ERROR] Cannot open camera {cam_id}")
        return None

    objpoints, imgpoints = [], []
    images_captured = 0
    last_capture_time = 0
    capture_interval = 1.5
    start_time = time.time()
    last_detected = False

    window_name = f'Auto-Calib CAM{cam_id}'

    while images_captured < n_images:
        if time.time() - start_time > timeout:
            print(f"[TIMEOUT] {timeout}s elapsed, stopping")
            break

        ret, frame = cap.read()
        if not ret:
            continue

        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        found, corners = cv2.findChessboardCorners(gray, CHESSBOARD_SIZE, None)
        detected_now = False

        if found:
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
            corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
            cv2.drawChessboardCorners(display, CHESSBOARD_SIZE, corners2, found)
            detected_now = True

            elapsed = time.time() - last_capture_time
            if elapsed >= capture_interval:
                objpoints.append(objp)
                imgpoints.append(corners2)
                images_captured += 1
                last_capture_time = time.time()

                img_path = os.path.join(save_dir, f"calib_{images_captured:02d}.jpg")
                cv2.imwrite(img_path, frame)
                print(f"  [{images_captured}/{n_images}] Captured at ({corners2[0][0][0]:.0f}, {corners2[0][0][1]:.0f})")

        status = "FOUND" if found else "SEARCHING"
        color = (0, 255, 0) if found else (0, 0, 255)
        cv2.putText(display, f"CAM{cam_id} Auto-Calibration | {status} | {images_captured}/{n_images}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        cv2.putText(display, f"Elapsed: {int(time.time()-start_time)}s | Timeout: {timeout}s",
                    (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 0), 1)

        cv2.imshow(window_name, display)
        if cv2.waitKey(1) & 0xFF == 27:
            print("[USER STOP] ESC pressed")
            break

    cv2.destroyWindow(window_name)
    cap.release()

    if images_captured < 3:
        print(f"[ERROR] Only {images_captured} images, need >= 3")
        return None

    print(f"\nCalibrating with {images_captured} images...")
    ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(
        objpoints, imgpoints, gray.shape[::-1], None, None)

    if ret:
        mean_error = 0
        for i in range(len(objpoints)):
            imgpoints2, _ = cv2.projectPoints(objpoints[i], rvecs[i], tvecs[i], mtx, dist)
            error = cv2.norm(imgpoints[i], imgpoints2, cv2.NORM_L2) / len(imgpoints2)
            mean_error += error
        mean_error /= len(objpoints)

        print(f"\n[CAM{cam_id}] Calibration SUCCESS:")
        print(f"  mtx (camera matrix):")
        print(f"    fx={mtx[0,0]:.2f}, fy={mtx[1,1]:.2f}")
        print(f"    cx={mtx[0,2]:.2f}, cy={mtx[1,2]:.2f}")
        print(f"  dist: {dist.flatten()[:5]}")
        print(f"  reprojection error: {mean_error:.4f} px")
        print(f"  images: {images_captured}")

        os.makedirs(save_dir, exist_ok=True)
        npz_path = os.path.join(save_dir, f"calib_cam{cam_id}.npz")
        np.savez(npz_path, mtx=mtx, dist=dist, mean_error=mean_error,
                 n_images=images_captured, objpoints=objpoints, imgpoints=imgpoints)
        print(f"  Saved: {npz_path}")

        return {'mtx': mtx, 'dist': dist, 'mean_error': mean_error}

    print(f"[ERROR] Calibration failed")
    return None

def main():
    if len(sys.argv) < 2:
        print("Usage: python auto_calibrate.py <cam_id> [n_images] [timeout]")
        print("  e.g.: python auto_calibrate.py 0 20 120")
        return

    cam_id = int(sys.argv[1])
    n_images = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    timeout = int(sys.argv[3]) if len(sys.argv) > 3 else 120

    result = auto_calibrate(cam_id, f"calibration/cam{cam_id}", n_images, timeout)
    if result:
        print(f"\n=== CAM{cam_id} DONE ===")
    else:
        print(f"\n=== CAM{cam_id} FAILED ===")

if __name__ == "__main__":
    main()

