# TikTok captions, measured

TikTok writes down what is said in most videos with speech, and yt-dlp can read it. This repository measures how often a TikTok
has captions, in which languages, and whether TikTok still hands them over when a cloud server asks.

```sh
git clone https://github.com/founden-bot/tiktok-captions-measured && cd tiktok-captions-measured
pip install "yt-dlp[default]" && python tests/measure.py 3
```

## What it found on 23 December 2026

The three newest videos of 58 accounts, 174 in all, read from an office line and by [eight GitHub machines](../../actions/workflows/measure.yml), each with an address of its own.

| | Office line | 4 GitHub machines, yt-dlp alone | 4 with `curl-cffi` |
|---|---|---|---|
| Details came | 172 of 174 | 172 of 174 | 169 to 172 |
| Had captions | 112 | 111 or 112 | 109 to 112 |
| Caption files came | all | all | all |
| Seconds a video, median | 0.7 | 0.6 to 0.7 | 0.7 on one, 6.2 to 6.4 on three |

- **A cloud server is not refused.** For YouTube the same kind of machine gets [almost nothing](https://github.com/founden-bot/youtube-transcripts-measured).
- **By kind of account:** news 53 of 75 videos, teachers 21 of 27, business and technology 17 of 30, entertainment 21 of 42.
- **An English translation comes first.** Four videos had two tracks, the words spoken (Spanish or Arabic) and TikTok's own English translation, and all four listed the translation first. TikTok marks each track: `ASR` is what it heard, `LC` what the creator wrote, `MT` a translation. yt-dlp drops that mark.
- **`curl-cffi` did not help here.** yt-dlp recommends it for TikTok, but three of the four machines that had it were ten times slower, and one of those did not get an account's list (3 videos). We do not know why.

These are large accounts. Small ones may differ, and so may thousands of videos an hour: this test asks for 174.

It reads the newest videos of the public accounts in `tests/accounts.txt`. No video is downloaded and no account is needed.

To read one TikTok's captions without any code, paste its link at
[suprsonic.ai/tiktok-transcript](https://suprsonic.ai/tiktok-transcript?utm_source=tiktok-captions-measured&utm_medium=github).
For a whole account,
[pick its videos](https://suprsonic.ai/tiktok-profile-transcripts?utm_source=tiktok-captions-measured&utm_medium=github) and
save the transcripts as one file.

Made by [Suprsonic](https://suprsonic.ai/?utm_source=tiktok-captions-measured&utm_medium=github). Not affiliated with TikTok or yt-dlp.
MIT license.
