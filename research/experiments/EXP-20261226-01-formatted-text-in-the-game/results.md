# EXP-20261226-01: A tag colours only the start of a message, chat line or timer in Return of Rome, and elsewhere shows as letters

- Status: proposed
- Outcome: undecided
- Plan: d4dd66ac6e215afcb077452d40389a18bc3c3e7a
- Findings: [F-0043](../../findings/F-0043-return-of-rome-colours-only-from-the-start.md), [F-0044](../../findings/F-0044-a-slide-does-not-cut-a-long-text.md), [F-0045](../../findings/F-0045-aoe2-shows-tags-as-letters.md)

## Result

Build 101.103.57257, English, 1920 by 1080, one run on 2026-12-26.

Both games are undecided by the rule of the plan. Return of Rome: both controls hold (a red or blue tag at the start of a message colours it, a line feed breaks a line in the hints), but the start colour of a slide after a mission was not read. AoE2 DE: no trigger message was seen, so its control was not tried.

`yes` shown as meant, `letters` the tag or mark stands there, `-` the place is not there.

### Return of Rome

| Place | Colour start | Colour middle | b | i | Line feed | `\n` | Lists | Variable | ō é | Other scripts | Longest whole |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Instructions | - | - | - | - | - | - | - | - | - | - | - |
| Hints | letters | letters | letters | letters | yes | letters | yes | letters | yes | yes, but Ἀ is `?` | 4500, scrolls |
| Scouts | letters | letters | letters | letters | yes | letters | yes | letters | yes | yes, but Ἀ is `?` | 1000 or more, scrolls |
| History | - | - | - | - | - | - | - | - | - | - | - |
| Victory | - | - | - | - | - | - | - | - | - | - | - |
| Loss | letters | letters | not read | not read | yes | not read | not read | not read | not read | not read | 4050 or more, scrolls |
| Objective in the panel | letters | letters | letters | letters | yes | letters | yes, `+ ` and `- ` first become marks | yes | yes | yes, but Ἀ is `?` | 1000, scrolls |
| Objective on the screen | letters | letters | letters | letters | yes | letters | `+ ` and `- ` first become marks | yes | yes | yes | 200, wraps |
| Trigger message | yes for red and blue; no for yellow and grey (green, with a stray or lost sign) | letters | letters | letters | yes | letters | yes | yes | yes | yes, but Ἀ is `?` | 600, wraps |
| Chat | as the message | letters | letters | letters | yes | letters | yes | yes | yes | yes, but Ἀ is `?` | 600; the box shows the last 5 lines |
| Timer | yes for red and aqua | letters | letters | letters | no: what follows is drawn over the next timer | not read | as written | letters | not read (covered) | not read (covered) | 100 |
| Name of a player | letters | letters | letters | not read | breaks on the statistics page, only the first line in Diplomacy | letters | as written | letters | yes | yes | about 20 seen at once, a longer name moves sideways |
| Name of an object | letters | letters | letters | not read | no: stays on one line | letters | as written | letters | yes | yes | about 30 seen at once, a longer name moves sideways |
| Campaign title and mission names | letters | letters | letters | letters | no: the name ends there | not read | not read | not read | yes (title) | not read | 47 |
| Slide before | letters | letters | letters | letters | yes | letters | yes | letters | yes | yes, but Ἀ is `?` | about 1100 above the buttons, see below |
| Slide after | not read | letters | letters | letters | yes | letters | yes | letters | yes | yes, but Ἀ is `?` | 300 or more |

The victory text of the scenario did not appear in the campaign. The loss text appeared after Quit Current Game in `2. Colour first`.

### AoE2 DE

| Place | Colour start | Colour middle | b | i | Line feed | `\n` | Lists | Variable | ō é | Other scripts | Longest whole |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Instructions | - | - | - | - | - | - | - | - | - | - | - |
| Hints | not read | letters | letters | letters | yes | letters | yes | letters | yes | yes, but Ἀ is `?` | not measured |
| Scouts | not read | letters | letters | letters | yes | not read | not read | not read | not read | not read | not measured |
| History | - | - | - | - | - | - | - | - | - | - | - |
| Victory | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read |
| Loss | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read |
| Objective in the panel | not read | letters | letters | letters | yes | not read | not read | not read | not read | not read | not measured |
| Objective on the screen | not read | letters | letters | letters | yes | letters | `+ ` and `- ` first become marks | yes | yes | yes | 200, wraps |
| Trigger message | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read |
| Chat | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read |
| Timer | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read |
| Name of a player | letters | letters | letters | not read | breaks on the statistics page | letters | as written | letters | yes | yes | not measured |
| Name of an object | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read | not read |
| Campaign title and mission names | letters | letters | letters | letters | no: the name ends there | not read | not read | letters (title) | yes (title) | not read | 47 |
| Slide before | letters | letters | letters | letters | yes | letters | yes | letters | yes | yes, but Ἀ is `?` | not measured |
| Slide after | letters | letters | letters | letters | yes | not read | not read | not read | not read | not read | not measured |

### Once

| Question | Answer |
|---|---|
| Which tabs does the Objectives window have? | Objectives, Hints and Scouts, in both games. No Instructions, no History |
| Up to which letter count is each story seen in our box? | 450 whole. 3700: about 1100 above the buttons and about 1400 to the lower edge of the screen. The pictures of 800, 1500 and 2500 were taken before the text had appeared |
| Moved on by hand, does the sound go on over the slides? | Yes, the tones kept rising and did not start again. The times of the changes are not from the screen (deviation 5) |
| Moved on by `Duration`, does the sound go on, and do the slides go on by themselves? | Yes and yes. Slides of 10 seconds changed at 12.6 and 22.5 s of the recording, tones 1 to 8 rose every 4 seconds without starting again, and the sound stopped when the show was left. `listen` says `goes on` (deviations 6 and 10) |
| Which markdown, HTML and icon lines did anything? | Not tried |
| Does one bad tag spoil what stands behind it? | Not tried |
| Does `Font` colour a slide? | Yes, the whole slide was red |
| What does a slide show for a tab and for curly quotes? | A tab shows as an empty box (R2-slide08). Curly quotes show as written (R2-slide10) |

### The slide box

The text is not cut at `TextRect` and no bar to scroll appears. It runs on over the buttons and off the screen. It appears letter by letter, about 30 in a second: about 600 after 19 s, 1080 after 34 s.

## Observations without a claim

- A trigger message with a yellow or grey tag at its start came out green: `<YELLOW>` left a `>` in front, `<GREY>` took the `0` of the number behind it. Both look as if 7 signs were cut, the length of `<GREEN>`.
- Both AoE2 DE missions were won in game second 1 with nobody doing anything. Why is not known.
- In Return of Rome the six players without units were announced as defeated at the start, and deleting the Market did not declare the loss.

## Kept outside git

In the folder of the recordings of the game host, `text-test-4187`. Three raw files of the analysis were deleted after the run. They can be made again from the recordings.

| File | SHA-256 |
|---|---|
| R1-screen.png | `3908bdd2921e01509d0800cb384f192277de5ca370032cd189e613cedb0dfc46` |
| R2-slide01.png | `a7bc82309f5063011370d4c438e5a5a92556c0ddfaf720651a67f117b94fb2c2` |
| R2-slide05-b.png | `6d8cbe2267f247a1f35bd4b44e5a040078a4adc814baa91622931c10049b771a` |
| R2-slide05-c.png | `e8f1a8e6bfe097f2b28c0108def2f7f7b4490bae908514e25118f22a01c51a0a` |
| R2-slide05-d.png | `0be1a8dac0ed4b9bc00ea1e8d55ae7735fcc82c20fe644d707f8ccec760f232e` |
| R2-slide06.png | `e37548b0d8efed1ebced92582e7f06b34288267a8d458605353ff47764fbcc72` |
| R2-slide07.png | `2638c16ab58feb83596b051bc49af91aa7e5c0a2a1c990013ddd0229d9cc7692` |
| R2-slide08.png | `57d9cb9ecbb02aeae8a23e6634ad5ab909b66f78e4d52e7b542ac046b01283d0` |
| R2-slide09.png | `2204ffa9db7b3b53c977bd4d044ba411c0a1aa3abc62bb1788abe0130c630b22` |
| R2-slide10.png | `bd60af6c1b1023e4a9c8303e71626b7e378a9b90a99c92adb19f738ee34c4f52` |
| R2-slide11.png | `3fbfdbc6bde7d38153b680aa6549b35aed0b145d07f75ffd62c78c6cb43a3d79` |
| R2-slide12.png | `9e7aea37584ec4bd2298c2a57bf87e92ad524e99a9b440013c4fd075e5f027f5` |
| R2-slide13.png | `9436f700048f2906748142f424cbe99d2c91eed9d31764db1d262042e4a859d5` |
| R3-map.png | `71cf34d5887dc0de74db32836d870e1d43d4849820b4287b27ab2e88005152af` |
| R3-objwin.png | `caa08168d14a82d1daf484c21ab09bc3684c2bc1edf2f7f78bf8d320826ac219` |
| R3-obj-p6.png | `ff1ab16118bfed4a7593a51bf8dcb0444e6e4f0a3b3165c5e6af28712ccf7f9a` |
| R3-obj-end-b.png | `4408d8eaae2489256530616e2a6acfc61faff1d8b7b105e29c945886edbbaa2c` |
| R3-obj-end.png | `12ff72d3f28919b7869a1d8bcac64729edf0d865488221016e813a65174e321d` |
| R3-hints-top.png | `c8f4f7db152bab931b139f2e4d7b67a987bbf2c6a7f497d3c459bffd704ffde6` |
| R3-hints-var.png | `6398dc226f3ee765ab6a4ee67c8e0696b162598bd4b896159789ca00eddfc2cc` |
| R3-hints-end.png | `ab276dec1a724f30123798a8c0214a79249469db3c815b23faae0a6379102e63` |
| R3-scouts-top.png | `c7f2e65648cc66810f713742563f05c3970d7bd1a75bae823cb7dff4f8093d09` |
| R3-scouts-end.png | `6d59f1cd38f48917d06d2c7df16848eaf431e8c82fc47c5b7169eb96e0279206` |
| R4-after1.png | `02f9f1f3bfe6a0a4ffa17eb61f380005a2d392a185abd4c98f2a9578074ac4a7` |
| R4-after2.png | `b48b2ecc63d60045b274a4033b95d7ac1ec4027e457f6c0750f852f7f7cca810` |
| R4-after3.png | `12a1bee8dd5bca56c579e86206cccb331247e9d7b2310bb7cfdefd99acda154d` |
| R4-screen.png | `806b196f5b0bd849b8bf73d60c592093669ea867a6d2621272df4cc19efce9d0` |
| R6-obj-top.png | `bdd2fc32555510cd1accd02a57c37aa7d74cc2f519d6df89dac67d4afb0b158e` |
| R6-hints-top.png | `06ad67dd670e880361375259308c213e259200b81fe1a45cedc60c09b01e0edc` |
| R6-hints-end.png | `5123759f0f74a867fe30b7cb835d9b4b1c4f4c2bd8229c712ead93f5bcfcc3ac` |
| R6-scouts-top.png | `8e913a57f23b163f535f5d7b044085f2b7abaddaa472cfbb0e61b6f4e1a8601e` |
| R6-loss.png | `5fcd1ebab2e3dc749b2f07b666504759c6188d46dac9c2f1d8a6f8a637abb972` |
| R7-after.png | `63d3a6ccf6cccf3f9bdcff5f94fc374870ec15f79a6d6d51a419dc3d5329df35` |
| R8-diplomacy.png | `13b7bb48371b5f9e0a202a4256951567519b9bbbc01bcd9527f795f453ab46ab` |
| R9-h1.png | `699bd4341c8d95fe851858b516ef3b9657046bf03bc6ffa59896d6ffc6bd5f05` |
| R9-h2.png | `49aaad930e8fd19d3f655885cd8e9279bf1f56ba44e64f8694aab8151530977c` |
| R9-h3.png | `4bf4a83cc27115bdedce59bca7bbf8f7345e564467f44d48b0fd67f4e8f632d5` |
| R9-h4.png | `68fbfd9e85d5dcc9cdcadb9060d0774100c82e1cf698dbe40a656ba465a10470` |
| R9-h5.png | `43ed18135bd907d32fc317e638f33dd0a431bed377440523968f9e4ba44e2585` |
| R9-h6.png | `3743a9772b504a1ed7dd061b16619ac965f88a83e9d95514ae3ea5981b2a98e2` |
| R10-m1.png | `24226e5c5ff2087e9adba5a115cecbfa9c943a4fca6fda6f0dbbcebbfe66f20c` |
| R10-m4.png | `2d1b43b8a0d1b0658d6a4ceefc743eaa67b60390341f64dc78f1fbc73f231c27` |
| R10-m6.png | `00839196b39bd2331a2421e2dbf3156a0be0befccc410e4fe282da74246006b2` |
| R10-m8.png | `ce7c389bb7bd2435db10877a22a6fb1093847f83055b7d3ba67f5fa874dfc505` |
| R11-loss-page.png | `6afed5a8ceaa07f9887c4047c927b4fa28567cafd3549f2f4b7272dc989e633b` |
| R13-m1.png | `6c365bb915d9ca55c09fd32c897af6fd5d63ce14d7e0dcef8c63b6c36f5e171a` |
| R13-m2.png | `d4e4440232d07ad393e951aace559198bcb61e6cdad7d4d31ed4436a64670881` |
| R13-m3.png | `a50d76d38cc6d37fa9475d7e308ea16b20e028ff462c89ae4a550e819c70fe40` |
| R13-m4.png | `bbd23fc1fb877f4fb1423bd9ee329b4cadcf4ab5ad8eb4d02031a58e72c7f252` |
| R13-m5.png | `d6eb2022c5cb24b5ee5a5879dcb85afa70f96d5a00e5358d1f40389c2701b4cd` |
| R13-m6.png | `edb41ac9118506cfb4a51cd33f61ff261964580768f48660b14682d51c3492ad` |
| R13-m7.png | `f51a9f0caa10f6e98dfd1065b651351ebb1a890561f756354cceb6139e1c0679` |
| R13-m8.png | `6007e4f9eb702a38d0c24f6f1c129bee9b061b1662b30b4201f5fc692e810e63` |
| R13-m9.png | `ef445764fae2538160111169ced386e4e5fb4975611709bc2ad3584303a6eade` |
| A0-screen.png | `2f89f62fc79d35d144467e8fd8981c3fadb71814048dbddcad62abc4a4f9a038` |
| A1-slide1.png | `59b0821bbc4b5582883101d5ced2fddc30aaef97dfec1cf8544b0eb650a0b414` |
| A1-slide4.png | `50aa9ca3626db293ea0404103dba837590be95873e52c8847fa13126238a9574` |
| A1-slide5.png | `f51f7dc2ba75b2e1ce47142918810e917adcfce7e834a6844d478d8ed45adfc6` |
| A1-slide6.png | `da17de79b228a86e2686e5ab130bd5f2c6c237802b327ea094c524ac2fef9252` |
| A1-slide7.png | `8a10f04f916a592e9b03a4a4b0cc514b528abdbc7e06d19ece4cb7acc4ebe81f` |
| A1-slide8.png | `6510e92ba3f9e87f34d9f962981ab866a011ca3c8537f4a5e30bd28e464a30ae` |
| A1-slide10.png | `154c5f00ae5b0e620470a4eef83e9976186d8bfff3aac82899d5c49484bfe9dc` |
| A1-window.png | `341172d3695446b0796ec3fe824ef812cffff935d51b5a3df0c27e42508397ff` |
| A1-hints-top.png | `b085758d519f2e897e699c34ed9e1cb521580f3ebe306b2a0f7636f5358ef615` |
| A1-hints-var.png | `3a813c6029fe99b0526fe34dbc06fd193c81b56af65ce39b633a9fcecc76f194` |
| A1-scouts.png | `430835dc515a82d20c8f8a564a80632af61324c0d939a2be384ea6d9b05dbed5` |
| A2-map.png | `b32527ca72cd23f9622f4e2307d94d12d034c3b2df3bfc1d0c6bc84d81922183` |
| A3-after1.png | `1fe081e2c4a4e777686b97fc63d04198b19ab940d88331382fc60c46388f2666` |
| A3-page.png | `a4c50fd87434dc7cac1e08c907f85605be5ea9775848707c4dc5ee07bd421fcc` |
| A5-after.png | `e66d818ae0699770db172b4d8ffdc04de0587127ad4644379478ea318ed3401b` |
| trial.wav | `e59f18eb0291b8e87b696c4f2887bfb67c0e22f83d5a20c77994aab9194fc2e3` |
| R5.mkv | `a466702708f6b31239fe3f0d12ab04a393a357d8470768949ad0774cdf382efc` |
| R5-sound.wav | `807333e75538c0fd507e89795e650aacfbba10a5b2fbf93e0e597c585ed8d8b9` |
| R7.mkv | `7caa061c35630d83d8a9d8e907555b8ce740870c341b67f628e9b18950f06e37` |
| R7-sound.wav | `dda18509720b4161978f3659a7ec062031ae82b446965ef5cf3386fdbc5a0edd` |
| R7b.mkv | `82923f7e708202b1885e07e9ab1a3b4ec1f64aebca6d5d37416dcca30792258b` |
| R7b-sound.wav | `64ae0dcb3502b43c74027a41ee15bd7c9343b54f2d74e1e6a3f30bed4cfedfda` |
| R7c.mkv | `3d5dc94c6fd4433e0c87778b8688f063d8bb0e8a16b06a7a53e17a7cb88bde21` |
| R7c-sound.wav | `f0daf0b7775286b5af5f0351bedb486c58b159281fed7f88804d96921806b96d` |
