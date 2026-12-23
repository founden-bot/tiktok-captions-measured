# TikTok captions, measured

TikTok writes down what is said in most videos with speech, and yt-dlp can read it. This repository measures how often a TikTok
has captions, in which languages, and whether TikTok still hands them over when a cloud server asks.

```sh
git clone https://github.com/founden-bot/tiktok-captions-measured && cd tiktok-captions-measured
pip install "yt-dlp[default,curl-cffi]" && python tests/measure.py 3
```

It reads the newest videos of the public accounts in `tests/accounts.txt`. No video is downloaded and no account is needed.

Made by [Suprsonic](https://suprsonic.ai/?utm_source=tiktok-captions-measured&utm_medium=github). Not affiliated with TikTok or yt-dlp.
MIT license.
