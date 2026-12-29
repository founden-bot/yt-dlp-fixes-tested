# yt-dlp on a server: "Sign in to confirm you're not a bot"

yt-dlp works on your own computer, and on a server YouTube answers `Sign in to confirm you're not a bot`. There are many fixes for it on the
internet. Every Monday this repository tries each of the free ones on cloud machines and writes down what came of it.

Eight public videos, asked for with every fix, on GitHub's cloud machines:

<!-- results -->

**28 December 2026, yt-dlp 2026.12.12.** yt-dlp by itself got 10% of the videos, and none of the fixes got clearly more. All 51 downloads that worked were of one video, https://www.youtube.com/watch?v=dQw4w9WgXcQ, and the other videos were refused every time: a fix tried on that video alone seems to work when it does not.

| What was tried | Linux, 4 machines | Windows, 2 machines |
|---|---|---|
| yt-dlp by itself | 6 of 64 | 4 of 32 |
| `--extractor-args youtube:player_client=tv` | 3 of 32 | 2 of 16 |
| `--extractor-args youtube:player_client=mweb` | 3 of 32 | 2 of 16 |
| `--extractor-args youtube:player_client=web_embedded` | 3 of 32 | 2 of 16 |
| `--extractor-args youtube:player_client=web_safari` | 3 of 32 | 2 of 16 |
| `--extractor-args youtube:player_client=android_vr` | 3 of 32 | 2 of 16 |
| `--extractor-args youtube:player_client=ios` | 3 of 32 | 2 of 16 |
| `--impersonate chrome` | 3 of 32 | 2 of 16 |
| `bgutil-ytdlp-pot-provider` | 3 of 32 | not tried |
| `bgutil-ytdlp-pot-provider with player_client=mweb` | 3 of 32 | not tried |

What YouTube said instead of a video: 356 times "not a bot", 8 times "ERROR: [youtube] jNQXAC9IVRw: Video unavailable. This content isn’t available.", 8 times "ERROR: [youtube] aqz-KE-bpKQ: Video unavailable. This content isn’t available.", 8 times "Requested format is not available".

The machines asked from addresses of Microsoft Corporation (5), Amazon.com, Inc. (1).

<!-- /results -->

**Another library than yt-dlp?** pytube, ytdl-core, youtubei.js, youtube-transcript-api, YoutubeExplode and ten more are tried every day in [youtube-library-status](https://github.com/founden-bot/youtube-library-status).

Every week so far is in [history.csv](history.csv), and each machine's own answers are in
[the runs](https://github.com/founden-bot/yt-dlp-fixes-tested/actions/workflows/weekly.yml).

## Why it happens

YouTube looks at the address a request comes from. Addresses of AWS, Google Cloud, Azure, Hetzner and other clouds are known, and it turns most of them
away for most videos. A home address is rarely turned away: on 24 December 2026 the same yt-dlp got all eight videos on an ordinary home connection.

So a fix that changes what yt-dlp says about itself (another player client, a browser's fingerprint, a PO token) helps where YouTube only doubts the
program. Where it refuses the address, it changes nothing.

## What to do, in this order

1. **Update, wherever you are.** `pip install -U "yt-dlp[default,deno]"`. YouTube has needed a JavaScript runtime since the end of 2025, and this brings
   Deno along. On your own computer that is usually all.
2. **On a server, look at the table above.** If a fix got clearly more than yt-dlp by itself this week, try it: it is free.
3. **If the address is refused, let another address ask.**
   - **A computer at home** can do the downloads, or be the proxy your server uses (`yt-dlp --proxy socks5://...`). Free, and as reliable as that computer.
   - **A residential proxy**, at about $4 to $8 per GB: `yt-dlp --proxy http://user:password@host:port`. Good for many small files.
   - **Cookies of a signed-in account** (`--cookies cookies.txt`) work for a while. YouTube changes them often, and
     [yt-dlp's wiki](https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies) warns that it can ban the account.
   - **An API that fetches the video for you.** We make one, so read this as its maker's word:
     [yt-dlp-suprsonic](https://github.com/founden-bot/yt-dlp-suprsonic) is a yt-dlp plugin that asks YouTube first and, only when it refuses, gets the
     file through [Suprsonic](https://suprsonic.ai/apis/video-download?utm_source=yt-dlp-fixes-tested&utm_medium=readme). Your yt-dlp command stays as it
     is. On 23 December 2026 it got 32 of 32 on GitHub's machines, where yt-dlp by itself got 4
     ([the run](https://github.com/founden-bot/yt-dlp-suprsonic/actions/workflows/usual-fixes.yml)).

```bash
pip install -U yt-dlp-suprsonic
export SUPRSONIC_API_KEY=omk_...
yt-dlp "https://www.youtube.com/watch?v=jNQXAC9IVRw"
```

[A key](https://suprsonic.ai/get-api-key?utm_source=yt-dlp-fixes-tested&utm_medium=readme) comes with 25 free credits and needs no card. A refused video costs 3
credits, its sound 2, and one YouTube gives your server costs nothing. 500 credits are $9 once, valid for 12 months.

In a GitHub workflow, a notebook or AWS Lambda: [download-video-action](https://github.com/founden-bot/download-video-action),
[video-downloader-colab](https://github.com/founden-bot/video-downloader-colab), [yt-dlp-aws-lambda](https://github.com/founden-bot/yt-dlp-aws-lambda).

## What the messages mean

| YouTube or yt-dlp says | What it means |
|---|---|
| `Sign in to confirm you're not a bot` | YouTube turns this address away. Go to step 3. |
| `rate-limited by YouTube for up to an hour` | Too many requests from this address. Wait, then ask for less at a time: `-t sleep`. |
| `HTTP Error 429: Too Many Requests` | The same. |
| `HTTP Error 403: Forbidden` | YouTube named the file and then kept it. Mostly an old yt-dlp: update it. |
| `Requested format is not available` | yt-dlp could not read all formats. Often the JavaScript runtime is missing: step 1. |

## Try it on your server

```bash
git clone https://github.com/founden-bot/yt-dlp-fixes-tested && cd yt-dlp-fixes-tested
pip install -U "yt-dlp[default,deno,curl-cffi]"
python measure.py results.json
```

It takes about three minutes, downloads 10 KB of each video and prints what every fix got. What your cloud's addresses get is worth knowing for others: open an
[issue](https://github.com/founden-bot/yt-dlp-fixes-tested/issues) with the name of the cloud and your `results.json`.

## Not tested here

Cookies, because an account can be banned for it. Residential proxies, which cost money on every run. VPNs such as Cloudflare WARP, whose addresses change from
one hour to the next.

Not affiliated with yt-dlp, YouTube or GitHub. Made by [Suprsonic](https://suprsonic.ai/?utm_source=yt-dlp-fixes-tested&utm_medium=readme). MIT license.
