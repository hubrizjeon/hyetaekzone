#!/usr/bin/env bash
# 혜택존 사이트 업데이트 (index.html 수정 후 이 스크립트 실행)
set -euo pipefail
cd "$(dirname "$0")"

MSG="${1:-update: $(date '+%Y-%m-%d %H:%M')}"

if git diff --quiet && git diff --cached --quiet && [ -z "$(git status --porcelain)" ]; then
  echo "변경사항이 없습니다."
  exit 0
fi

git add -A
git commit -m "$MSG"
# GitHub Actions(자동 정리·핫딜)가 먼저 올린 커밋이 있으면 합친 뒤 올립니다
# 겹친 곳이 핫딜 스크립트가 매번 새로 만드는 페이지뿐이면 이쪽(방금 만든 최신본)으로 정리합니다.
if ! git pull --rebase -q; then
  CONF=$(git diff --name-only --diff-filter=U)
  OTHER=$(printf '%s\n' $CONF | grep -vxF -e index.html -e hotdeal.html -e my.html -e privacy.html -e admin.html -e terms.html || true)
  if [ -n "$CONF" ] && [ -z "$OTHER" ]; then
    echo "ℹ️ 자동 핫딜 새로고침과 겹친 페이지($CONF)를 이번 판으로 정리합니다."
    git checkout --theirs $CONF && git add $CONF && GIT_EDITOR=true git rebase --continue >/dev/null
  else
    git rebase --abort || true
    echo "❌ GitHub 쪽 변경과 겹쳐 자동으로 합치지 못했습니다 ($OTHER). git status 를 확인하세요."
    exit 1
  fi
fi
git push

echo
echo "✅ 푸시 완료 (GitHub). Cloudflare Pages 에 올립니다..."
# 주 주소는 Cloudflare Pages. 실패해도 GitHub 푸시는 이미 끝났으니 경고만 남깁니다.
if WRANGLER_HIDE_BANNER=true bash scripts/cf_deploy.sh >/tmp/hz-cf-deploy.log 2>&1; then
  echo "✅ Cloudflare 배포 완료"
  echo "🔗 https://hyetaekzone.pages.dev/"
else
  echo "⚠️ Cloudflare 배포 실패 — /tmp/hz-cf-deploy.log 확인 (GitHub Pages 는 30~60초 뒤 반영)"
  tail -5 /tmp/hz-cf-deploy.log
  exit 2
fi
