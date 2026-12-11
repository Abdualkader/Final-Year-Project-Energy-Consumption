import os
import fitz
import shutil

doc = fitz.open(r'..\EnerVision - Final.pdf')
out_dir = os.path.join('docs', 'figures')
os.makedirs(out_dir, exist_ok=True)

ml_figs = [
    ('ml/evaluation/figures/week_10_model_comparison.png', 'model_comparison_bar.png'),
    ('ml/evaluation/figures/actual_vs_predicted.png', 'actual_vs_predicted.png'),
    ('ml/evaluation/figures/residuals_analysis.png', 'residuals_analysis.png'),
    ('ml/evaluation/figures/week_10_walk_forward_vs_holdout.png', 'walk_forward_vs_holdout.png'),
    ('data/exploration/monthly_consumption_trend.png', 'monthly_consumption_trend.png'),
    ('data/exploration/monthly_seasonal_comparison.png', 'monthly_seasonal_comparison.png'),
]

for src, dst_name in ml_figs:
    if os.path.exists(src):
        dst = os.path.join(out_dir, dst_name)
        shutil.copyfile(src, dst)
        print(f'Copied {src} -> {dst}')

# Render slides to crisp PNGs
page_map = {
    10: 'use_case_diagram.png',
    11: 'class_diagram.png',
    12: 'sequence_diagram.png',
    13: 'database_design_diagram.png',
    14: 'architectural_design_diagram.png',
    16: 'ui_landing_page.png',
    17: 'ui_login_page.png',
    18: 'ui_data_management.png',
    19: 'ui_prediction_screen.png',
}

for page_num, filename in page_map.items():
    page = doc[page_num - 1]
    pix = page.get_pixmap(dpi=150)
    target = os.path.join(out_dir, filename)
    pix.save(target)
    print(f'Rendered Page {page_num} -> {target} ({pix.width}x{pix.height})')
