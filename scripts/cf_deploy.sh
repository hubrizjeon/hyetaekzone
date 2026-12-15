#!/usr/bin/env bash
# 혜택존을 Cloudflare Pages(hyetaekzone 프로젝트)에 올립니다.
#   bash scripts/cf_deploy.sh
# 공개용 파일만 dist 폴더에 모아 올립니다 (스크립트·Worker·인수인계 문서·시안은 올리지 않음).
# 인증: 로컬은 `npx wrangler login`, GitHub Actions 는 CLOUDFLARE_API_TOKEN·CLOUDFLARE_ACCOUNT_ID 비밀값.
set -euo pipefail
cd "$(dirname "$0")/.."

PROJECT=hyetaekzone
DIST=$(mktemp -d)
trap 'rm -rf "$DIST"' EXIT

cp ./*.html ./*.png manifest.webmanifest "$DIST"/
for d in blog blog-assets; do
  [ -d "$d" ] && cp -R "$d" "$DIST"/
done

npx --yes wrangler@4 pages deploy "$DIST" --project-name "$PROJECT" --branch main --commit-dirty=true
echo "🔗 https://$PROJECT.pages.dev/"
