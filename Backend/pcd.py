"""Scale-bounded ROI + CLAHE from final_pcd_cashew_convnext_tiny.ipynb."""
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage


def estimate_border_background_lab(lab: np.ndarray, border_frac: float = 0.08) -> np.ndarray:
    h, w, _ = lab.shape
    b = max(4, int(round(min(h, w) * border_frac)))
    left_p = np.median(lab[:, :b, :], axis=1)
    right_p = np.median(lab[:, w - b :, :], axis=1)
    top_p = np.median(lab[:b, :, :], axis=0)
    bot_p = np.median(lab[h - b :, :, :], axis=0)

    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    horiz = (1.0 - xs) * left_p[:, None, :] + xs * right_p[:, None, :]
    vert = (1.0 - ys) * top_p[None, :, :] + ys * bot_p[None, :, :]
    bg = 0.55 * horiz + 0.45 * vert
    return cv2.GaussianBlur(bg.astype(np.float32), (0, 0), sigmaX=max(h, w) * 0.06)

def segment_cashew_cielab_morphology(rgb_orig: np.ndarray, work_size: int = 512, border_frac: float = 0.08):
    rgb_work = cv2.resize(rgb_orig, (work_size, work_size), interpolation=cv2.INTER_AREA)
    rgb_smooth = cv2.GaussianBlur(cv2.medianBlur(rgb_work, 5), (5, 5), 1.0)
    lab = cv2.cvtColor(rgb_smooth.astype(np.float32) / 255.0, cv2.COLOR_RGB2Lab)
    bg_lab = estimate_border_background_lab(lab, border_frac=border_frac)

    dL = lab[:, :, 0] - bg_lab[:, :, 0]
    da = lab[:, :, 1] - bg_lab[:, :, 1]
    db = lab[:, :, 2] - bg_lab[:, :, 2]

    warm_chroma = np.hypot(np.maximum(0.0, db), 0.75 * np.maximum(0.0, da))
    if float(np.median(bg_lab[:, :, 0])) < 45.0:
        chroma_gate = np.clip((warm_chroma - 2.5) / 8.0, 0.15, 1.0)
        saliency = 1.35 * warm_chroma + 0.65 * np.maximum(0.0, dL) * chroma_gate
    else:
        not_blue_shadow = (lab[:, :, 2] > -4.0).astype(np.float32)
        necrotic_dark = np.maximum(0.0, -dL - 40.0) * 0.70 * not_blue_shadow
        saliency = 1.45 * warm_chroma + necrotic_dark

    b = max(4, int(round(work_size * border_frac)))
    b_mask = np.zeros((work_size, work_size), dtype=bool)
    b_mask[:b, :] = b_mask[-b:, :] = b_mask[:, :b] = b_mask[:, -b:] = True
    b_vals = saliency[b_mask]
    b_med = float(np.median(b_vals))
    b_mad = float(np.median(np.abs(b_vals - b_med))) + 1e-3
    t_low = max(float(np.quantile(b_vals, 0.995)) + 2.5 * b_mad, b_med + 6.0 * b_mad, 7.5)
    t_high = max(t_low * 1.45, 11.5)

    margin = max(3, int(round(work_size * 0.03)))
    interior = np.zeros((work_size, work_size), dtype=bool)
    interior[margin : work_size - margin, margin : work_size - margin] = True

    mask_low = (saliency >= t_low) & interior
    mask_high = (saliency >= t_high) & interior
    if not np.any(mask_high):
        c_sal = saliency[interior]
        mask_high = (saliency >= np.quantile(c_sal, 0.985)) & interior
        mask_low = (saliency >= np.quantile(c_sal, 0.965)) & interior

    mask = ndimage.binary_propagation(mask_high, mask=mask_low)
    mask_u8 = cv2.morphologyEx(mask.astype(np.uint8) * 255, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))

    num_lbl, labels, stats, centroids = cv2.connectedComponentsWithStats(mask_u8, connectivity=8)
    if num_lbl > 1:
        best_lbl, best_score = 1, -1.0
        mid = work_size * 0.5
        for lbl in range(1, num_lbl):
            area = float(stats[lbl, cv2.CC_STAT_AREA])
            if area < 25:
                continue
            cx, cy = centroids[lbl]
            dist_n = np.hypot(cx - mid, cy - mid) / (work_size * 0.707)
            score = area * float(saliency[labels == lbl].mean()) * (1.15 - 0.55 * dist_n)
            if score > best_score:
                best_score, best_lbl = score, lbl
        mask_main = (labels == best_lbl).astype(np.uint8) * 255
        comp_span = max(int(stats[best_lbl, cv2.CC_STAT_WIDTH]), int(stats[best_lbl, cv2.CC_STAT_HEIGHT]))
    else:
        mask_main, comp_span = mask_u8, 80

    close_k = min(15, max(5, int(round(comp_span * 0.10)) | 1))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_k, close_k))
    mask_closed = cv2.morphologyEx(mask_main, cv2.MORPH_CLOSE, k_close)
    mask_final = ndimage.binary_fill_holes(mask_closed > 0).astype(np.uint8) * 255
    return saliency, mask_final

def extract_square_roi(rgb_orig: np.ndarray, mask_512: np.ndarray, out_size: int = 224,
                       pad_ratio: float = 0.18, neutral_bg=(205, 205, 205), min_side_frac: float = 0.0):
    orig_h, orig_w = rgb_orig.shape[:2]
    work_size = mask_512.shape[0]
    ys, xs = np.nonzero(mask_512 > 0)
    if len(xs) >= 10:
        x1_w, x2_w, y1_w, y2_w = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    else:
        x1_w = y1_w = int(work_size * 0.2)
        x2_w = y2_w = int(work_size * 0.8)

    sx, sy = orig_w / float(work_size), orig_h / float(work_size)
    cx_o, cy_o = 0.5 * (x1_w + x2_w) * sx, 0.5 * (y1_w + y2_w) * sy
    min_side = max(96, int(round(min_side_frac * min(orig_h, orig_w))))
    side = max(min_side, int(round(max((x2_w - x1_w + 1) * sx, (y2_w - y1_w + 1) * sy) * (1.0 + 2.0 * pad_ratio))))

    if side > 5000:
        raise ValueError("Area objek terlalu besar. Perkecil foto.")
    half = side // 2
    x1, y1 = int(round(cx_o)) - half, int(round(cy_o)) - half
    x2, y2 = x1 + side, y1 + side

    pad_l, pad_t = max(0, -x1), max(0, -y1)
    pad_r, pad_b = max(0, x2 - orig_w), max(0, y2 - orig_h)
    cx1, cy1, cx2, cy2 = max(0, x1), max(0, y1), min(orig_w, x2), min(orig_h, y2)

    rgb_crop = rgb_orig[cy1:cy2, cx1:cx2]
    mask_orig = cv2.resize(mask_512, (orig_w, orig_h), interpolation=cv2.INTER_LINEAR)
    mask_crop = mask_orig[cy1:cy2, cx1:cx2]

    if any(p > 0 for p in (pad_l, pad_t, pad_r, pad_b)):
        rgb_crop = cv2.copyMakeBorder(rgb_crop, pad_t, pad_b, pad_l, pad_r, cv2.BORDER_CONSTANT, value=neutral_bg)
        mask_crop = cv2.copyMakeBorder(mask_crop, pad_t, pad_b, pad_l, pad_r, cv2.BORDER_CONSTANT, value=0)

    rgb_roi = cv2.resize(rgb_crop, (out_size, out_size), interpolation=cv2.INTER_AREA)
    mask_roi = cv2.resize(mask_crop, (out_size, out_size), interpolation=cv2.INTER_LINEAR)
    return rgb_roi, mask_roi

def enhance_and_composite_roi(rgb_roi: np.ndarray, mask_roi: np.ndarray, pcd_cfg: dict) -> Image.Image:
    neutral_bg = pcd_cfg.get("neutral_bg_rgb", (205, 205, 205))
    use_illum = pcd_cfg.get("use_fg_illum_norm", False)
    use_clahe = pcd_cfg.get("use_clahe", True)

    if use_illum:
        lab_f = cv2.cvtColor(rgb_roi, cv2.COLOR_RGB2LAB).astype(np.float32)
        fg_m = mask_roi > 127
        if int(fg_m.sum()) >= 50:
            l90 = float(np.quantile(lab_f[:, :, 0][fg_m], 0.90))
            if l90 > 20.0:
                raw_g = np.log(np.clip(pcd_cfg["target_l90"] / 255.0, 0.05, 0.98)) / np.log(np.clip(l90 / 255.0, 0.05, 0.98))
                gamma = float(np.clip(raw_g, pcd_cfg["gamma_min"], pcd_cfg["gamma_max"]))
                lab_f[:, :, 0] = np.clip(((np.clip(lab_f[:, :, 0] / 255.0, 0.0, 1.0)) ** gamma) * 255.0, 0.0, 255.0)
            l80 = float(np.quantile(lab_f[:, :, 0][fg_m], 0.80))
            hi_m = fg_m & (lab_f[:, :, 0] >= l80)
            if int(hi_m.sum()) >= 15:
                b_med = float(np.median(lab_f[:, :, 2][hi_m]))
                b_shift = float(np.clip((pcd_cfg["target_b_highlight"] - b_med) * pcd_cfg["b_shift_blend"], -pcd_cfg["b_shift_max"], pcd_cfg["b_shift_max"]))
                lab_f[:, :, 2] = np.clip(lab_f[:, :, 2] + b_shift, 0.0, 255.0)
        lab_u8 = np.clip(np.round(lab_f), 0, 255).astype(np.uint8)
    else:
        lab_u8 = cv2.cvtColor(rgb_roi, cv2.COLOR_RGB2LAB)

    if use_clahe:
        clahe = cv2.createCLAHE(clipLimit=pcd_cfg["clahe_clip"], tileGridSize=tuple(pcd_cfg["clahe_grid"]))
        l_eq = clahe.apply(lab_u8[:, :, 0])
        wb = pcd_cfg["clahe_blend"]
        lab_u8[:, :, 0] = np.clip(wb * l_eq + (1.0 - wb) * lab_u8[:, :, 0], 0, 255).astype(np.uint8)
        rgb_enh = cv2.cvtColor(lab_u8, cv2.COLOR_LAB2RGB)
    else:
        rgb_enh = cv2.cvtColor(lab_u8, cv2.COLOR_LAB2RGB) if use_illum else rgb_roi

    alpha = cv2.GaussianBlur(mask_roi.astype(np.float32) / 255.0, (3, 3), 0.8)[:, :, None]
    canvas = np.full_like(rgb_enh, neutral_bg, dtype=np.uint8)
    comp = np.clip(np.round(alpha * rgb_enh + (1.0 - alpha) * canvas), 0, 255).astype(np.uint8)
    return Image.fromarray(comp)
