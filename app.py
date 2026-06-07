import streamlit as st
import requests
from bs4 import BeautifulSoup
from ebooklib import epub
import time
import random

headers = {
    "User-Agent": "Mozilla/5.0"
}

def book_describe(book_url):
    book_web = requests.get(book_url, headers=headers, timeout=20)
    soup = BeautifulSoup(book_web.content, "html.parser", from_encoding='UTF-8')

    book_list = soup.find("div", {"class": "book-list clearfix"})
    if book_list is None:
        st.error("找不到章節目錄，可能是網站擋 Streamlit")
        st.stop()

    content = book_list.find("ul").find_all("li")
    content_list = []

    for i in range(len(content)):
        j = "https://www.banxia.la" + content[i].find("a")["href"]
        content_list.append(j)

    detail = soup.find("div", {"class": "book-describe"})
    name = detail.h1.text
    author = detail.p.a.text

    return content_list, name, author


def chapter(url, page): 
    sec = 20
    a = 0

    while a == 0:
        try:
            web = requests.get(url, headers=headers, timeout=20)
            a = 1 
        except:
            time.sleep(sec)
            sec = sec + 10
          
    soup = BeautifulSoup(web.content, "html.parser", from_encoding='UTF-8')  

    content = soup.find("div", {"id": "nr1"})

    if content is None:
        st.error(f"找不到章節內容：{url}")
        st.stop()

    for match in content.find_all('span'):
        match.decompose()

    chap_name = soup.find("h1", {"id": "nr_title"}).text
    
    chap = epub.EpubHtml(title=chap_name, file_name=str(page) + '.xhtml') 
    chap.set_content("<h1>" + chap_name + "</h1><p>" + str(content) + "</p>")
    print(str(chap_name))

    return chap, str(chap_name)


st.title("MakeBook")

book_url = st.text_input("輸入網址")

if st.button("開始"):
    chap_urls, book_name, book_author = book_describe(book_url)

    book = epub.EpubBook()
    book.set_identifier('sample123456')
    book.set_title(book_name)
    book.add_author(book_author)
    book.set_language("zh-Hant")

    chap_list = ["nav"]
    page = 0

    progress_bar = st.progress(0)
    status_text = st.empty()

    total_chapters = len(chap_urls)

    for i in range(total_chapters):
        chap_url = chap_urls[i]
        new_chap, chap_name = chapter(chap_url, page)
        book.add_item(new_chap)

        page = page + 1
        chap_list.append(new_chap)

        progress_bar.progress((i + 1) / total_chapters)
        status_text.write(f"正在下載：{i + 1}/{total_chapters} {chap_name}")

        time.sleep(3)

    book.toc = tuple(chap_list[1:])
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = chap_list

    file_name = book_name + ".epub"
    epub.write_epub(file_name, book)

    with open(file_name, "rb") as f:
        st.download_button(
            label="下載 EPUB",
            data=f,
            file_name=file_name,
            mime="application/epub+zip"
        )