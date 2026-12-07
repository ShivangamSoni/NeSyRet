# features/

Built 2026-09-06 21:06 by `code/features/run_all.py`.

| Collection | Rows | Captions | CLIP file | Arrays |
|---|---|---|---|---|
| mami_test | 1000 | 1000 | yes | {'ids': [1000], 'v': [1000, 768], 'u_text': [1000, 768], 'u_caption': [1000, 768]} |
| wbms | 2118 | 2118 | yes | {'ids': [2118], 'v': [2118, 768], 'u_text_ocr': [2118, 768], 'u_text_clean': [2118, 768], 'u_caption': [2118, 768]} |
| mami_train | 10000 | 10000 | yes | {'ids': [10000], 'v': [10000, 768], 'u_text': [10000, 768], 'u_caption': [10000, 768]} |

Captioner: Salesforce/blip-image-captioning-large, beams 3, max 40 new tokens. Encoder: openai/clip-vit-large-patch14, fp16 on GPU, L2-normalised projected embeddings, text truncated at 77 tokens.
Ids are `split/file_name` (MAMI) and `wbms/<manifest id>`. Regenerate with the same script; never edit by hand.
