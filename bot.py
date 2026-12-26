import argparse
import json
import os
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone

import requests

# 50 天循環資料庫 (Day 1 ~ Day 50)，以 2026-09-01 為 Day 1 基準點
BASE_DATE = date(2026, 9, 1)
FLUORITE_DATA = [
    "4", "11", "火山遺跡", "8", "8", "2", "2", "2", "1", "1",
    "4", "8", "4", "1", "火山遺跡", "8", "8", "6", "2", "2",
    "遺跡", "5", "11", "11", "2", "12", "4", "11", "7", "9",
    "4", "4", "7", "5", "3", "7", "7", "1", "5", "9",
    "11", "6", "2", "2", "3", "12", "11", "火山遺跡", "8", "5",
]
OAK_DATA = [
    "1", "10", "5", "10", "4", "7", "3", "松林", "3", "5",
    "12", "2", "8", "4", "8", "6", "8", "12", "10", "7",
    "12", "8", "6", "11", "2", "9", "3", "6", "2", "11",
    "遺跡", "遺跡", "11", "9", "10", "3", "6", "9", "4", "10",
    "松林", "7", "6", "11", "2", "12", "4", "12", "遺跡", "2",
]

HK_TZ = timezone(timedelta(hours=8))  # 香港時間，冇夏令時間
WEEKDAY_CHARS = "一二三四五六日"  # Monday=0 ... Sunday=6


def env_flag(name):
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes")


def format_location(value):
    """數字加「號區域」，地名（遺跡／松林／火山遺跡）照原樣。"""
    return f"{value} 號區域" if value.isdigit() else value


def display_width(text):
    """等寬字體格數：中文字同 emoji 計 2 格，其餘計 1 格。"""
    return sum(
        2 if unicodedata.east_asian_width(ch) in "WF" or ord(ch) > 0xFFFF else 1
        for ch in text
    )


def pad(text, width):
    return text + " " * max(0, width - display_width(text))


def location_on(day):
    index = (day - BASE_DATE).days % 50
    return OAK_DATA[index], FLUORITE_DATA[index]


def build_table(start):
    """start 係星期日，砌星期日至星期六共 7 行，逐欄對位。"""
    lines = [pad("日期", 12) + pad("🌳溜溜木🌳", 11) + "💎螢石💎"]
    for offset in range(7):
        day = start + timedelta(days=offset)
        oak, fluorite = location_on(day)
        label = f"{day:%m/%d}（{WEEKDAY_CHARS[day.weekday()]}）"
        lines.append(
            pad(label, 12)
            + pad(format_location(oak), 11)
            + format_location(fluorite)
        )
    return "\n".join(lines)


def build_payload(start):
    end = start + timedelta(days=6)
    return {
        "username": "心動小鎮採集小助手",
        "avatar_url": "https://i.imgur.com/P480et0.jpeg",
        "embeds": [{
            "title": f"📢 本週採集點預報 ({start:%Y-%m-%d} 至 {end:%Y-%m-%d})",
            "description": f"```\n{build_table(start)}\n```",
            "color": 3447003,
            "footer": {"text": "心動小鎮 • 50天循環規律自動推播 • 由諾諾贊助"},
        }],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true",
                        help="只印 payload，唔發去 Discord")
    parser.add_argument("--date", help="dry-run 用：指定星期日日期 YYYY-MM-DD")
    args = parser.parse_args()

    dry_run = args.dry_run or env_flag("DRY_RUN")
    if args.date and not dry_run:
        parser.error("--date 只可以同 --dry-run 一齊用")

    today = (date.fromisoformat(args.date) if args.date
             else datetime.now(HK_TZ).date())

    # 保險掣：非星期日唔發。就算 cron-job.org 未改到每週，
    # 星期一至六嘅觸發都唔會重複發週報洗版。
    if today.weekday() != 6 and not dry_run and not env_flag("FORCE_SEND"):
        print(f"今日 {today} 唔係星期日，跳過發送。")
        return 0

    # 本星期 = 今日起（星期日）至星期六；dry-run/force 時用該週星期日
    start = today - timedelta(days=(today.weekday() + 1) % 7)
    payload = build_payload(start)

    if dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    webhook_url = os.environ.get("DISCORD_WEBHOOK")
    if not webhook_url:
        print("錯誤：未設定 DISCORD_WEBHOOK", file=sys.stderr)
        return 1

    response = requests.post(webhook_url, json=payload, timeout=30)
    print(f"Discord Response Status Code: {response.status_code}")
    if not response.ok:
        print(response.text, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
