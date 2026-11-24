# gsm8k_v1 (truth snapshot)

30 grade-school maths problems from the GSM8K test split, used by the Math Crew workflow as its source of truth (the reference answer of each problem).

- selection rule and rebuild command: `scripts/build_gsm8k_snapshot.py` (whole-number answers, at most 3 calculation steps, first 30 in file order)
- source: GSM8K (OpenAI, 2021), MIT licence (github.com/openai/grade-school-math); modified only by selecting a subset
- source file `data/raw/gsm8k/test.parquet`, SHA-256 `2e394f52f37b49ec2d762fa67f40d50fa2ac1499b788902bde466f3dc55d7511`
