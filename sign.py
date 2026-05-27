import os
import json
import hashlib
import requests
import time

# ================= 1. 读取多账号配置 =================
accounts_env = os.environ.get("ACCOUNTS_JSON")

if not accounts_env:
    print("❌ 致命错误：找不到账号库！请检查 GitHub Secrets 中的 ACCOUNTS_JSON 是否配置正确。")
    exit(1)

try:
    # 将 JSON 字符串解析为 Python 列表
    account_list = json.loads(accounts_env)
except Exception as e:
    print(f"❌ 解析账号配置失败，请检查 JSON 格式是否正确（逗号、引号等）：{e}")
    exit(1)

# 模拟手机浏览器的基础请求头
base_headers = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Mobile Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": "https://mifan.61.com",
    "Referer": "https://mifan.61.com/dist/index.html",
    "X-Requested-With": "XMLHttpRequest"
}


def do_login(session, mi_account, pwd_md5):
    """执行登录并获取身份令牌 (Token)"""
    login_url = "https://mifan.61.com/api/v1/login"
    login_payload = {
        "gid": "689",
        "uid": mi_account,
        "password": pwd_md5,
        "tad": "encrypt",
        "encrypt": "true"
    }

    response = session.post(login_url, headers=base_headers, data=login_payload)

    if response.status_code == 200:
        res_json = response.json()
        if res_json.get("code") == 200 and "token" in res_json:
            print("🎉 登录成功！")
            return res_json["token"]
        else:
            print(f"❌ 登录失败: {res_json}")
    else:
        print(f"❌ 网络请求失败，状态码: {response.status_code}")
    return None


def do_daily_sign(session, token):
    """执行每日签到"""
    sign_url = "https://mifan.61.com/api/v1/event/dailysign/"

    sign_headers = base_headers.copy()
    sign_headers["Authorization"] = token

    response = session.post(sign_url, headers=sign_headers, data={})

    if response.status_code == 200:
        print("🚀 签到结果:", response.json())
    else:
        print(f"❌ 签到请求失败，状态码: {response.status_code}")


# ================= 2. 循环执行所有账号 =================
if __name__ == "__main__":
    print(f"=== 🚌 找到 {len(account_list)} 个账号，开始执行批量打卡 ===")

    for index, user_data in enumerate(account_list):
        mi_account = user_data.get("account")
        plain_password = user_data.get("password")

        print(f"\n--- 正在处理第 {index + 1} 个账号: {mi_account} ---")

        # 为每个账号创建一个独立的网络会话，防止 Cookie 串号
        current_session = requests.Session()
        password_md5 = hashlib.md5(plain_password.encode('utf-8')).hexdigest()

        # 执行登录和签到
        auth_token = do_login(current_session, mi_account, password_md5)
        if auth_token:
            do_daily_sign(current_session, auth_token)

        # 安全机制：如果不是最后一个账号，暂停 5 秒再继续
        if index < len(account_list) - 1:
            print("⏳ 休息 5 秒，准备切换下一个账号...")
            time.sleep(5)

    print("\n=== ✨ 所有账号处理完毕 ===")
