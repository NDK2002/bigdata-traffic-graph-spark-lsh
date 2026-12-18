#!/usr/bin/env bash
# Chuẩn hoá và ghép các đoạn video quay riêng thành một file nộp.
# Mỗi đoạn được đưa về 1920x1080, 30 fps, H.264 + AAC 48 kHz stereo,
# âm lượng chuẩn -16 LUFS (loudnorm 2 lượt), rồi nối theo thứ tự truyền vào.
# Chạy được trên macOS (bash 3.2) và Linux. Cần ffmpeg + ffprobe trong PATH.
set -euo pipefail
export LC_NUMERIC=C

usage() {
  cat <<'EOF'
Cách dùng:
  ghep_video.sh -o OUT.mp4 [-s PHU_DE.srt] [--burn] [-k] CLIP1 [CLIP2 ...]

  -o OUT.mp4     file kết quả
  -s FILE.srt    phụ đề UTF-8. Mặc định gắn dạng bật/tắt được (soft sub)
  --burn         in cứng phụ đề lên hình thay vì gắn soft sub
  -k             giữ thư mục tạm để kiểm tra
  -h             in hướng dẫn

Kết quả phụ: OUT.chapters.txt chứa mốc bắt đầu của từng đoạn (dán vào mô tả khi nộp).
EOF
}

OUT="" SRT="" BURN=0 KEEP=0
CLIPS=()
while [ $# -gt 0 ]; do
  case "$1" in
    -o) [ $# -ge 2 ] || { echo "Thiếu giá trị cho -o." >&2; usage >&2; exit 2; }; OUT="$2"; shift 2 ;;
    -s) [ $# -ge 2 ] || { echo "Thiếu giá trị cho -s." >&2; usage >&2; exit 2; }; SRT="$2"; shift 2 ;;
    --burn) BURN=1; shift ;;
    -k) KEEP=1; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Tham số không hợp lệ: $1" >&2; usage >&2; exit 2 ;;
    *) CLIPS+=("$1"); shift ;;
  esac
done

[ -n "$OUT" ] || { usage >&2; exit 2; }
[ "${#CLIPS[@]}" -ge 1 ] || { echo "Cần ít nhất 1 clip." >&2; exit 2; }
for c in "${CLIPS[@]}"; do [ -f "$c" ] || { echo "Không thấy file: $c" >&2; exit 2; }; done
[ -z "$SRT" ] || [ -f "$SRT" ] || { echo "Không thấy phụ đề: $SRT" >&2; exit 2; }
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || { echo "Thiếu ffmpeg/ffprobe (macOS: brew install ffmpeg)." >&2; exit 2; }

TARGET_I=-16 TARGET_TP=-1.5 TARGET_LRA=11
VF="scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps=30,format=yuv420p"

TMP="$(mktemp -d "${TMPDIR:-/tmp}/ghep_video.XXXXXX")"
cleanup() { [ "$KEEP" -eq 1 ] && echo "Giữ thư mục tạm: $TMP" || rm -rf "$TMP"; }
trap cleanup EXIT

has_audio() {
  [ -n "$(ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$1")" ]
}

duration_of() {
  ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$1"
}

json_field() {
  awk -v k="\"$1\"" -F'"' '$0 ~ k { print $4; exit }' "$2"
}

is_finite() {
  awk -v v="$1" 'BEGIN { exit !(v ~ /^[+-]?([0-9]+(\.[0-9]+)?|\.[0-9]+)$/) }'
}

hms() {
  awk -v t="$1" 'BEGIN { t=int(t+0.5); printf "%02d:%02d:%02d", int(t/3600), int((t%3600)/60), t%60 }'
}

i=0
mkdir -p "$(dirname "$OUT")"
: > "$TMP/list.txt"
: > "$OUT.chapters.txt"
start=0
for clip in "${CLIPS[@]}"; do
  i=$((i + 1))
  part="$TMP/part_$(printf '%02d' "$i").mp4"
  echo "[$i/${#CLIPS[@]}] Chuẩn hoá: $clip"

  if has_audio "$clip"; then
    ffmpeg -hide_banner -nostats -i "$clip" -vn \
      -af "loudnorm=I=$TARGET_I:TP=$TARGET_TP:LRA=$TARGET_LRA:print_format=json" \
      -f null - 2> "$TMP/ln_$i.log"
    sed -n '/^{/,/^}/p' "$TMP/ln_$i.log" > "$TMP/ln_$i.json"
    mi=$(json_field input_i "$TMP/ln_$i.json")
    mtp=$(json_field input_tp "$TMP/ln_$i.json")
    mlra=$(json_field input_lra "$TMP/ln_$i.json")
    mth=$(json_field input_thresh "$TMP/ln_$i.json")
    off=$(json_field target_offset "$TMP/ln_$i.json")
    if is_finite "$mi" && is_finite "$mtp" && is_finite "$mlra" && is_finite "$mth" && is_finite "$off"; then
      AF="loudnorm=I=$TARGET_I:TP=$TARGET_TP:LRA=$TARGET_LRA:measured_I=$mi:measured_TP=$mtp:measured_LRA=$mlra:measured_thresh=$mth:offset=$off:linear=true,aresample=48000"
    else
      echo "    (âm thanh quá nhỏ hoặc im lặng, bỏ qua loudnorm lượt 2)"
      AF="aresample=48000"
    fi
    ffmpeg -hide_banner -loglevel error -y -i "$clip" \
      -map 0:v:0 -map 0:a:0 -vf "$VF" -af "$AF" \
      -c:v libx264 -preset veryfast -crf 20 -r 30 \
      -c:a aac -b:a 160k -ar 48000 -ac 2 \
      -movflags +faststart "$part"
  else
    echo "    (clip không có tiếng, chèn track im lặng)"
    ffmpeg -hide_banner -loglevel error -y -i "$clip" \
      -f lavfi -i "anullsrc=channel_layout=stereo:sample_rate=48000" \
      -map 0:v:0 -map 1:a:0 -shortest -vf "$VF" \
      -c:v libx264 -preset veryfast -crf 20 -r 30 \
      -c:a aac -b:a 160k -ar 48000 -ac 2 \
      -movflags +faststart "$part"
  fi

  printf "file '%s'\n" "$part" >> "$TMP/list.txt"
  printf "%s  %s\n" "$(hms "$start")" "$(basename "$clip")" >> "$OUT.chapters.txt"
  start=$(awk -v a="$start" -v b="$(duration_of "$part")" 'BEGIN { print a + b }')
done

echo "Ghép ${#CLIPS[@]} đoạn"
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$TMP/list.txt" \
  -c copy -movflags +faststart "$TMP/joined.mp4"

if [ -z "$SRT" ]; then
  mv "$TMP/joined.mp4" "$OUT"
elif [ "$BURN" -eq 1 ]; then
  echo "In cứng phụ đề"
  cp "$SRT" "$TMP/sub.srt"
  (cd "$TMP" && ffmpeg -hide_banner -loglevel error -y -i joined.mp4 \
    -vf "subtitles=sub.srt:charenc=UTF-8:force_style='FontName=Arial,FontSize=20,Outline=1'" \
    -c:v libx264 -preset veryfast -crf 20 -c:a copy -movflags +faststart out.mp4)
  mv "$TMP/out.mp4" "$OUT"
else
  echo "Gắn phụ đề dạng bật/tắt"
  ffmpeg -hide_banner -loglevel error -y -i "$TMP/joined.mp4" -sub_charenc UTF-8 -i "$SRT" \
    -map 0 -map 1 -c copy -c:s mov_text -metadata:s:s:0 language=vie \
    -movflags +faststart "$OUT"
fi

echo "Xong: $OUT ($(hms "$(duration_of "$OUT")"))"
echo "Mốc từng đoạn: $OUT.chapters.txt"
cat "$OUT.chapters.txt"
