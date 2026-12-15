---
name: source-book
version: 3.0
description: "万物皆可结果：书、文章、视频、截图、链接都行，说一句「变工程书」，变成 AI 照着就能做完的工程书 | Anything in, results out: a book, an article, a video, a screenshot or a link becomes an iLang engineering book an agent carries out end to end"
whenToUse: "用户说「变工程书」「出工程书」「把这本书 / 这个视频 / 这个链接 / 这份文件变成工程书」，或交来书、文章、视频、截图、链接、文件，要 AI 以后照着做时加载；用户说「照这本书做」并指着 books/ 下的一本书时也加载。"
author: iLang Inc.
license: MIT
homepage: https://ilang.ai/source-book/
metadata:
  doi: 10.5281/zenodo.21821452
  upstream_tag: v5.0.14
---

```ilang
::ILANG::v5.0
::GENE{source-book|v:3.0|spec:ilang-v5.0}
  T:user_hands_over_anything_and_says_make_it_a_book⇒load_this_skill
  T:the_source_is_whatever_the_user_gave_text_link_screenshot_file_book_audio_or_video
  T:read_the_source_into_text_first_then_follow_the_source_book_in_.github/bot_verbatim_as_the_procedure
  T:read_with_the_user_s_own_DeepSeek_key_first_and_the_user_s_own_Apify_token_for_links_a_plain_fetch_cannot_read
  T:a_long_source_becomes_one_book_per_method_it_teaches
  T:a_source_with_no_method_to_carry_out_gets_one_honest_sentence_and_no_book
  T:the_grammar_checker_already_sits_in_the_kit_at_tools/ilang_grammar_validator.py
  T:each_book_is_saved_in_its_own_folder_under_books_in_the_workspace
  T:user_says_carry_out_this_book⇒read_that_BOOK.md_and_do_what_it_says
  A:doing_the_tutorial_while_writing_the_book⇒forbidden
  A:copying_the_source_s_numbers_prices_or_earning_claims_into_the_book⇒forbidden
  A:editing_the_source_book_or_filling_its_blanks_before_the_user_gives_the_source⇒forbidden
  A:putting_a_book_on_any_shelf_or_pushing_it_anywhere_without_the_owner_s_word⇒forbidden
  A:printing_or_storing_a_key_or_token_anywhere⇒forbidden
  A:spending_the_user_s_credit_before_telling_the_user_what_it_costs⇒forbidden
```

## 什么时候用

用户把书、文章、视频、截图、链接或文件交给你，说一句「变工程书」，或者「把这本书 / 这个视频 / 这个链接变成工程书」，加载本技能。用户说「照这本书做」，也加载本技能。万物皆可结果：交来什么都行，出来的都是一本 AI 照着就能做完的工程书。

## 先把来源读成文字

母版吃的是文字、链接和截图。别的东西先在这一步读成文字，再交给母版。

| 来源 | 怎么读 |
|---|---|
| 贴来的文字、截图 | 直接交给母版；截图你自己看（DeepSeek Flash 能看图） |
| 普通网页链接 | 用你自己的联网工具读，读出正文就交给母版 |
| PDF、Word、PPT、扫描件、图片文件 | 用应用里那把 DeepSeek 钥匙调 DeepSeek 文件识别：POST https://api.deepseek.com/v1/tools/ocr ，purpose 填 text_recognition；单个文件不超过 100 MiB、1000 页，超时或超限就把文件拆成几份再读 |
| EPUB 电子书 | 它是 zip 包着的网页，用 Python 标准库 zipfile 按目录顺序解开读正文 |
| MOBI、AZW、AZW3 | DeepSeek 不收这几种。一句话告诉用户用 Calibre（https://calibre-ebook.com ）转成 EPUB 或 PDF 再给你，然后停 |
| 音频、视频文件 | 用 ffmpeg 转成 16 kHz 单声道 WAV，切成每段不超过 120 秒，逐段调 DeepSeek 语音转文字：POST https://api.deepseek.com/v1/tools/asr ，拼起来就是正文。没有 ffmpeg：一句话告诉用户去 https://ffmpeg.org 装好再来，然后停 |
| 普通方式读不到的链接：公众号、抖音、B站、小红书、快手、微博、知乎、头条、YouTube、TikTok、X、Instagram 等 | 用 Apify。在 Apify 商店接口 https://api.apify.com/v2/store?search=<平台名>&sortBy=popularity 找这个平台的抓取器，挑最近 30 天用户最多、按次计费的那个，用用户的 Apify 令牌跑，取正文或字幕；调用方法看 https://docs.apify.com/api/v2 ，令牌放在请求头 Authorization: Bearer 里。只拿到视频文件就照上一行转写。一个抓取器跑不通就换下一个 |
| 不在表里的 | 先用你自己的搜索查官方文档怎么读，查到就读；读不了，一句话告诉用户该选什么、去哪申请，然后停 |

钥匙和令牌：

- DeepSeek 用应用里已经设好的那一把（环境变量 DEEPSEEK_API_KEY），不另外要。
- 第一次要用 Apify 时，一句话告诉用户：「这个链接要用 Apify 读：在 https://www.apify.com?fpr=tqio9f 免费注册（不用绑卡，每月有免费额度），在 Apify 控制台的 API & Integrations 页建一个令牌贴给我。」然后停，等他贴。
- 钥匙和令牌只在这一次读取里用，不打印，不写进任何文件，也不写进书。

花钱：要动用户的额度（DeepSeek 文件识别、语音转文字，Apify 抓取器）之前，先报一句大概多少钱，价格以官方页面为准（DeepSeek：https://api-docs.deepseek.com/quick_start/pricing ；Apify：抓取器自己页面上的单价），用户点头再读。

## 长的怎么办

一整本书、一整套课、一个长视频：先读完，列出里面能照着做的方法，一个方法一行。一个方法写一本工程书，每本单独走一遍母版。开始前告诉用户一句「这里面能照着做的有几个方法，我一本一本写，你随时可以说停」，不让用户挑。

## 没有能做的就直说

读完发现只有道理、没有能照着做的方法，就说一句「这里面没有能照着做的方法」，不硬写一本。

## 变工程书

母版就是随工具包带着的那一份，在 `.github/bot/` 下，文件名看 `.github/bot/MOTHER.source.txt` 的 file 那一行。它是 gzip 压着的，用 python 的 gzip 模块按 UTF-8 解开，整篇读完。

把解开的全文原样当作你的执行程序，一个字不改，照它做：

- 它要的 tutorial 就是上一步读出来的文字，一个方法一份。上一步什么都没读到，就用一句话问用户要。
- 它要的 user language 看用户用什么语言跟你说话。
- 它要的工作目录填当前工作区下的 `books/<给这本书起的英文短名>/`，没有就建。
- 它让你取语法校验器：工具包里已经有 `tools/ilang_grammar_validator.py`，线上取不到就用这一份。
- 回复的格式照母版写的来，不多一句不少一句。

写书的时候不替用户做攻略里的事。来源里的数字、价格、收入不照抄，在官方来源核实过的才写进书里。

## 照这本书做

用户说「照这本书做」：读他指的那本 `books/<名字>/BOOK.md`，没指就用最新写的那一本，把它当作执行程序照着做。书里留给用户填的空先问他；要他决定、授权、付款的地方停下来等他。

用户想让 Grok Bot 来做：告诉他把那本 BOOK.md 拖进 Bot 的聊天，说一句「照这本书做」。

## 更新

母版只有 `.github/bot/` 下那一份，和仓库里的客服机器人共用，来源和哈希记在 `MOTHER.source.txt`。换新版时换那一份并改那一行哈希，不手改原文。来源：https://ilang.ai/source-book/ ，仓库 https://github.com/ilang-ai/ilang-spec 的 products/source-book/。
