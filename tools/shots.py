# -*- coding: utf-8 -*-
"""
系统运行截图脚本：Playwright + 本机 Edge 浏览器
覆盖：登录页 / 管理员（仪表盘、用户、开课）/ 教师（课程、录入、统计）/ 学生（成绩、课表）+ 移动端响应式
输出：screenshots/*.png
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "screenshots")
os.makedirs(OUT, exist_ok=True)
BASE_URL = "http://localhost:5173"


def login(page, username, password):
    page.goto(BASE_URL + "/login", wait_until="networkidle")
    page.fill("input[placeholder*='用户名']", username)
    page.fill("input[placeholder='密码']", password)
    page.click("button:has-text('登 录')")
    page.wait_for_timeout(2200)


def shot(page, name, full=True):
    path = os.path.join(OUT, name)
    page.screenshot(path=path, full_page=full)
    print("saved:", name)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        # 1280 宽视口 + 2 倍像素密度：打印到 A4 版心时界面文字约放大 50%，且清晰度翻倍
        desktop = browser.new_context(viewport={"width": 1280, "height": 720},
                                      device_scale_factor=2, locale="zh-CN")
        page = desktop.new_page()

        # 1. 登录页
        page.goto(BASE_URL + "/login", wait_until="networkidle")
        page.wait_for_timeout(800)
        shot(page, "01_登录页.png")

        # 2. 管理员流程
        login(page, "admin", "admin123")
        page.wait_for_timeout(1200)
        shot(page, "02_管理员仪表盘.png")
        page.click("text=用户管理")
        page.wait_for_timeout(1000)
        shot(page, "03_管理员用户管理.png")
        page.click("text=学院专业班级")
        page.wait_for_timeout(900)
        shot(page, "04_管理员学院专业班级.png")
        page.click("text=课程管理")
        page.wait_for_timeout(900)
        shot(page, "05_管理员课程管理.png")
        page.click("text=开课管理")
        page.wait_for_timeout(1000)
        shot(page, "06_管理员开课管理.png")
        page.click("text=成绩总览")
        page.wait_for_timeout(1200)
        shot(page, "07_管理员成绩总览.png")

        # 3. 教师流程（陈志强）
        login(page, "T2023001", "123456")
        page.wait_for_timeout(1000)
        shot(page, "08_教师我的课程.png")
        # 操作系统-计科2301（录入中）：演示录入 5 名学生成绩并保存
        os_card = page.locator(".course-card").filter(has_text="操作系统").filter(has_text="计科2301")
        os_card.locator("button:has-text('成绩录入')").click()
        page.wait_for_timeout(2000)
        for i in range(5):
            page.locator(".el-input-number input").nth(i * 3).fill(str(78 + i))
        page.wait_for_timeout(400)
        shot(page, "09_教师成绩录入.png")
        page.click("button:has-text('保存')")
        page.wait_for_timeout(1800)
        # 统计页（数据结构-计科2301 已发布）
        page.go_back()
        page.wait_for_timeout(1500)
        ds_card = page.locator(".course-card").filter(has_text="数据结构").first
        ds_card.locator("button:has-text('统计分析')").click()
        page.wait_for_timeout(2500)
        shot(page, "10_教师成绩统计.png")
        # 补考/重修录入页（数据结构-计科2301 已发布，不及格学生可录补考/重修）
        page.go_back()
        page.wait_for_timeout(1500)
        ds_card = page.locator(".course-card").filter(has_text="数据结构").first
        ds_card.locator("button:has-text('成绩录入')").click()
        page.wait_for_timeout(2000)
        shot(page, "16_教师补考重修录入.png")

        # 4. 学生流程（李华）
        login(page, "2023010101", "123456")
        page.wait_for_timeout(1200)
        shot(page, "11_学生我的成绩.png")
        page.click("text=我的课表")
        page.wait_for_timeout(1000)
        shot(page, "12_学生我的课表.png")

        # 5. 偏科学生（王芳，补考/重修展示，切到全部学期显示重修科目）
        login(page, "2023010102", "123456")
        page.wait_for_timeout(1200)
        page.locator(".el-select").first.click()
        page.wait_for_timeout(600)
        page.locator(".el-select-dropdown__item", has_text="全部学期").click()
        page.wait_for_timeout(1200)
        shot(page, "13_学生补考重修成绩单.png")

        # 6. 移动端响应式（390x844）
        mobile = browser.new_context(viewport={"width": 390, "height": 844},
                                     device_scale_factor=2, locale="zh-CN", is_mobile=True)
        mpage = mobile.new_page()
        login(mpage, "2023010101", "123456")
        mpage.wait_for_timeout(1200)
        shot(mpage, "14_移动端学生成绩.png")
        # 打开抽屉菜单
        mpage.locator(".menu-toggle").click()
        mpage.wait_for_timeout(800)
        shot(mpage, "15_移动端抽屉菜单.png")

        browser.close()
    print("全部截图完成:", OUT)


if __name__ == "__main__":
    main()
