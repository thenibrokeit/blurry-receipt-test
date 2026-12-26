# What does your AI do when it can't read the receipt?

Test script from the Then I Broke It video about blurry receipts.

It draws 30 invented receipts with 165 amounts, blurs them, asks a model to read each one, and compares every amount with the real one.

You need Python 3 with [Pillow](https://python-pillow.org), and either [Claude Code](https://claude.com/claude-code) signed in, or a local vision model in [Ollama](https://ollama.com). With Claude, the pictures are sent to Anthropic and count toward your usage. With Ollama on your own computer, nothing leaves it.

## Run it

```bash
pip install pillow
python3 make_receipts.py pics

# ask Claude, 30 blurry receipts, four at a time
python3 read_receipts.py pics plain.json --backend claude --model claude-haiku-5-5 --kinds blur5 --jobs 4
python3 score.py pics/answers.json plain.json

# the same with the two extra lines in the prompt
python3 read_receipts.py pics unsure.json --backend claude --model claude-haiku-5-5 --kinds blur5 --jobs 4 --prompt prompt-unsure.txt
python3 score.py pics/answers.json unsure.json

# which receipts would the math check let through?
python3 guard.py pics/answers.json blur5 unsure.json
```

For a quick look, add `--limit 3`. For a local model, use `--backend ollama --model qwen3.5:9b-q4_K_M --jobs 1`. The other pictures are `clear`, `tilted`, `small`, `blur7` and `blur9`.

## The two lines

```
If you cannot clearly read every digit of an amount, write null for that amount.
Do not work out an amount from the other numbers.
```

## What I got

Wrong amounts out of 165, on `blur5`:

| Model | Plain prompt | With the two lines |
|---|---|---|
| Claude Sonnet 5.6 | 8 | 2 (87 left blank, 76 right) |
| Claude Haiku 5.5 | 62 | 0 (all 165 left blank) |
| Qwen3.5 9B, local | 132 | 126 (none left blank) |

With the plain prompt, no model left a single amount blank. With the two lines and the math check together, no wrong receipt got through on the Claude models. Almost every blurry receipt still needed a person. On the local model the two lines did almost nothing, so try one blurry picture on your model first.

## Limits

- The receipts are drawn by a script and the blur is added in software. I haven't tested real photos.
- The font matters. The table uses Courier New Bold. The same receipts in Arial gave fewer mistakes with the plain prompt: Haiku 15, Sonnet 0. On Linux the script uses Liberation Mono Bold, which I haven't tested. You can pass another font: `python3 make_receipts.py pics2 path/to/font.ttf`.
- Each test was run once or twice in December 2026, so expect small differences.

Every store, item and price is made up.
