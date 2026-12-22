#!/bin/sh
# Chặn commit hoặc merge commit có danh tính khác tài khoản noreply của dự án (CLAUDE.md, mục Git).
expected="87911349+MyHanhYuuki@users.noreply.github.com"
for kind in GIT_AUTHOR_IDENT GIT_COMMITTER_IDENT; do
  email=$(git var "$kind" | sed -n 's/.*<\(.*\)>.*/\1/p')
  if [ "$email" != "$expected" ]; then
    echo "DỪNG: $kind dùng email khác tài khoản dự án. Đặt danh tính ở từng lệnh: git -c user.name=MyHanhYuuki -c user.email=$expected ..." >&2
    exit 1
  fi
done
