from urllib.parse import quote, urljoin
from bs4 import BeautifulSoup
from flask import Flask, Response, request
import requests

app = Flask(__name__)


@app.route("/")
def index():
  # URL入力フォームを表示
  return """
    <form action="/proxy" method="get">
        <input type="text" name="url" placeholder="https://example.com" style="width:300px;" required>
        <button type="submit">アクセス</button>
    </form>
    """


@app.route("/proxy")
def proxy():
  target_url = request.args.get("url")
  if not target_url:
    return "URLを指定してください", 400

  # ターゲットのページを取得
  headers = {"User-Agent": "Mozilla/5.0"}
  res = requests.get(target_url, headers=headers)
  content_type = res.headers.get("Content-Type", "")

  # HTMLの場合は、ページ内のリンクや画像URLをプロキシ経由に書き換える
  if "text/html" in content_type:
    soup = BeautifulSoup(res.text, "html.parser")

    # aタグ（リンク）の書き換え
    for tag in soup.find_all("a", href=True):
      full_url = urljoin(target_url, tag["href"])
      tag["href"] = f"/proxy?url={quote(full_url)}"

    # img, script, link（CSS）などのリソースURLの書き換え
    for tag in soup.find_all(["img", "script", "link"]):
      attr = "src" if tag.has_attr("src") else "href"
      if tag.has_attr(attr):
        full_url = urljoin(target_url, tag[attr])
        tag[attr] = f"/proxy?url={quote(full_url)}"

    return Response(str(soup), content_type=content_type)

  # 画像やCSS・JSなどはそのままバイナリで返す
  return Response(res.content, content_type=content_type)


if __name__ == "__main__":
  app.run(port=5000, debug=True)
