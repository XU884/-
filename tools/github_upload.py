# -*- coding: utf-8 -*-
"""
GitHub 上传（api.github.com 通道，绕开被墙的 github.com）：
1) 创建公开仓库「大学成绩管理系统」
2) 按 git ls-files 的文件清单，用 Git Data API 提交到 main 分支
用法：python tools/github_upload.py <ghp_token>
"""
import base64
import json
import subprocess
import sys
import urllib.parse
import urllib.request

BASE = "/".join(__file__.replace("\\", "/").split("/")[:-2])
API = "https://api.github.com"
REPO_NAME = "大学成绩管理系统"
COMMIT_MSG = (
    "feat: 大学成绩管理系统（Spring Boot 4 + Vue 3 + MySQL + Docker）\n\n"
    "含补考/重修成绩功能：教师发布后录入补考/重修，补考及格按 60 分记载、重修按实际分数记载，"
    "学生端绩点/学分按有效成绩计算。\n\n"
    "Co-Authored-By: Claude <noreply@anthropic.com>"
)


def api(token, method, path, payload=None):
    # 中文仓库名需要百分号编码（urllib 只接受 ASCII 路径）
    path = urllib.parse.quote(path, safe="/:{}")
    req = urllib.request.Request(API + path, method=method)
    req.add_header("Authorization", "token " + token)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "grade-management-upload")
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, data=data, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    token = sys.argv[1].strip()
    slug = sys.argv[2] if len(sys.argv) > 2 else REPO_NAME
    me = api(token, "GET", "/user")
    owner = me["login"]
    print("登录用户:", owner)

    # 1. 创建仓库（已存在则复用）
    try:
        repo = api(token, "POST", "/user/repos", {
            "name": REPO_NAME, "private": False,
            "description": "Java Web 课程设计：大学成绩管理系统（Spring Boot 4 + Vue 3 + MySQL + Docker）"})
        print("仓库已创建:", repo["html_url"])
    except urllib.error.HTTPError as e:
        if e.code == 422:
            repo = api(token, "GET", "/repos/%s/%s" % (owner, slug))
            print("仓库已存在:", repo["html_url"])
        else:
            raise

    # 2. 空仓库先放一个初始 README 提交（Git Data API 对空仓库会 409）
    head = None
    try:
        ref = api(token, "GET", "/repos/%s/%s/git/ref/heads/main" % (owner, slug))
        head = ref["object"]["sha"]
        print("已有 main 提交:", head[:7])
    except urllib.error.HTTPError as e:
        if e.code == 409:  # Git Repository is empty
            readme = ("# 大学成绩管理系统\n\nJava Web 课程设计\n\n"
                      "Spring Boot 4 + Vue 3 + MySQL + Docker，含补考/重修成绩管理。\n")
            api(token, "PUT", "/repos/%s/%s/contents/README.md" % (owner, slug),
                {"message": "init: README",
                 "content": base64.b64encode(readme.encode("utf-8")).decode("ascii")})
            ref = api(token, "GET", "/repos/%s/%s/git/ref/heads/main" % (owner, slug))
            head = ref["object"]["sha"]
            print("已初始化 main:", head[:7])
        else:
            raise

    # 3. 上传文件（blob -> tree -> commit -> ref）
    # ls-files -z：按 \0 分隔输出原始路径，避免中文路径被 git 转义
    out = subprocess.run(["git", "-C", BASE, "ls-files", "-z"], capture_output=True).stdout
    files = [p.decode("utf-8") for p in out.split(b"\0") if p]
    print("文件数:", len(files))
    tree = []
    for i, path in enumerate(files):
        with open(BASE + "/" + path, "rb") as f:
            content = base64.b64encode(f.read()).decode("ascii")
        blob = api(token, "POST", "/repos/%s/%s/git/blobs" % (owner, slug),
                   {"content": content, "encoding": "base64"})
        tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        if (i + 1) % 20 == 0:
            print("  已上传 %d/%d" % (i + 1, len(files)))
    tree_obj = api(token, "POST", "/repos/%s/%s/git/trees" % (owner, slug),
                   {"tree": tree})
    commit = api(token, "POST", "/repos/%s/%s/git/commits" % (owner, slug),
                 {"message": COMMIT_MSG, "tree": tree_obj["sha"], "parents": [head]})
    api(token, "PATCH", "/repos/%s/%s/git/refs/heads/main" % (owner, slug),
        {"sha": commit["sha"]})
    print("推送完成:", repo["html_url"])
    print("提交 sha:", commit["sha"])


if __name__ == "__main__":
    main()
