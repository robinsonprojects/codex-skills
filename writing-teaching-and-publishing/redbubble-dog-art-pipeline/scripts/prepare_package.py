#!/usr/bin/env python3
import argparse
import json
import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps


def parse_target(value):
    if 'x' not in value.lower():
        raise argparse.ArgumentTypeError('target must be WIDTHxHEIGHT')
    a, b = value.lower().split('x', 1)
    try:
        target = int(a), int(b)
    except ValueError as exc:
        raise argparse.ArgumentTypeError('target must be positive WIDTHxHEIGHT') from exc
    if min(target) <= 0:
        raise argparse.ArgumentTypeError('target dimensions must be positive')
    return target


def fit_inside(im, target):
    tw, th = target
    w, h = im.size
    scale = min(tw / w, th / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', target, (0, 0, 0, 0))
    canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2))
    return canvas, scale


def checker_preview(im, out):
    im = im.convert('RGBA')
    w, h = im.size
    max_edge = 1400
    scale = min(1.0, max_edge / max(w, h))
    if scale < 1:
        im = im.resize((round(w * scale), round(h * scale)), Image.Resampling.LANCZOS)
        w, h = im.size
    bg = Image.new('RGB', (w, h), (35, 35, 39))
    d = ImageDraw.Draw(bg)
    cell = max(24, round(min(w, h) / 24))
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if (x // cell + y // cell) % 2 == 0:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(82, 82, 88))
    bg.paste(im, (0, 0), im)
    bg.save(out, quality=92)


def solid_preview(im, out, color, max_edge=1400):
    preview = im.copy()
    preview.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
    bg = Image.new('RGB', preview.size, color)
    bg.paste(preview, (0, 0), preview)
    bg.save(out, quality=92)


def has_alpha(im):
    return im.mode in ('RGBA', 'LA') or ('transparency' in im.info)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--target', type=parse_target, default=(4000, 6000))
    ap.add_argument('--make-transparent', choices=['no'], default='no', help='Background removal is intentionally unsupported.')
    args = ap.parse_args()

    inp = Path(args.input).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    if out_dir.exists() and (not out_dir.is_dir() or any(out_dir.iterdir())):
        ap.error('Output folder must be new or empty; existing packages are never overwritten.')

    # Load before creating outputs so an invalid input leaves no partial package.
    with Image.open(inp) as opened:
        source_had_alpha = has_alpha(opened)
        source = ImageOps.exif_transpose(opened).convert('RGBA')
    out_dir.mkdir(parents=True, exist_ok=True)
    original_path = out_dir / ('original' + inp.suffix.lower())
    shutil.copy2(inp, original_path)
    source_path = out_dir / 'source.png'
    source.save(source_path)

    checker_preview(source, out_dir / 'preview_source.jpg')

    upscaled, scale = fit_inside(source, args.target)
    upscaled_path = out_dir / f'upscaled_{args.target[0]}x{args.target[1]}.png'
    upscaled.save(upscaled_path)
    checker_preview(upscaled, out_dir / 'preview_upscaled.jpg')

    preview_files = []
    for name, color in [('black', '#000000'), ('white', '#ffffff'),
                        ('gray', '#808080'), ('blue', '#1976d2')]:
        filename = f'preview_{name}.jpg'
        solid_preview(upscaled, out_dir / filename, color)
        preview_files.append(filename)
    solid_preview(upscaled, out_dir / 'preview_sticker_thumbnail.jpg', '#ffffff', 240)
    preview_files.append('preview_sticker_thumbnail.jpg')

    source_extrema = source.getchannel('A').getextrema()
    content_size = [max(1, round(edge * scale)) for edge in source.size]
    padding = [args.target[i] - content_size[i] for i in range(2)]
    meta = {
        'created_at': datetime.now().astimezone().isoformat(timespec='seconds'),
        'schema_version': 2,
        'original': str(original_path),
        'original_sha256': hashlib.sha256(original_path.read_bytes()).hexdigest(),
        'preparation_status': 'prepared; visual review pending',
        'background_status': 'unreviewed',
        'product_readiness': 'unverified',
        'resized_content_size': content_size,
        'padding_total_xy': padding,
        'previews': preview_files,
        'input': str(inp),
        'source': str(source_path),
        'source_size': source.size,
        'source_had_alpha': source_had_alpha,
        'source_alpha_extrema': source_extrema,
        'source_has_transparent_pixels': source_extrema[0] < 255,
        'output_alpha_extrema': upscaled.getchannel('A').getextrema(),
        'resampling': 'Lanczos resizing; no detail restoration',
        'target_size': args.target,
        'upscaled': str(upscaled_path),
        'upscale_scale': scale,
        'transparent': None,
        'transparent_removed_pixels': 0,
        'notes': []
    }
    meta['notes'].append('Existing alpha was preserved; this script does not remove backgrounds. Generate or correct transparency with the image tool.')
    if source_extrema == (255, 255):
        meta['notes'].append('Source is fully opaque. Correct transparency with the image tool unless rectangular artwork is intentional; RGBA does not imply a cutout.')
    elif source_extrema[1] == 0:
        meta['notes'].append('Source is fully transparent with no visible artwork; not upload-ready.')
    else:
        meta['notes'].append('Source contains non-opaque pixels; clean cutout quality requires visual inspection.')
    if any(padding):
        meta['notes'].append('Transparent padding was added to fit the canvas; the artwork background is unchanged.')
    if scale < 1:
        meta['notes'].append('This operation reduced the image; the upscaled filename is retained for compatibility.')
    if scale > 3:
        meta['notes'].append('Large resize factor; inspect linework at full resolution. More pixels do not establish more source detail.')

    (out_dir / 'package.json').write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))


if __name__ == '__main__':
    main()
