# Fine-tuning a small LLM to write SQL

I fine-tuned Llama 3.2 3B on my MacBook Air to turn questions into SQL. To check that it worked, I tested the model before and after training on the same 500 new questions, by running its SQL and comparing the results.

## Results

| 500 unseen questions | Strict score | Fair score |
|---|---|---|
| Original model | 61.6% | 66.0% |
| **Fine-tuned model** | **71.4%** | **76.2%** |

- **Strict:** the query returns exactly the same result as the correct answer.
- **Fair:** also accepts extra columns, or a missing column whose value is already in the question.

Training fixed 62 questions and broke 13. Both models got 130 wrong.

## Try it: ask your database

![The app answering a question](app.png)

You ask a question, the fine-tuned model writes the SQL, and the app shows the SQL and the answer.

- **Private:** the model and the data stay on your computer.
- **Safe:** the database is opened as read only, so a bad query cannot delete or change anything.
- **Checkable:** the SQL is always shown, because the model can be wrong.

I also tested it with 12 questions about a small sample shop (`shop_exam.py`):

- At first, the model guessed customer numbers it had not seen. A short hint in the prompt stopped this.
- It now gets 9 of 12 right. It still fails on "never ordered" questions, so the app warns when a result is empty.

With the model running (see "Run it" below):

```bash
python shop.py
MODEL_URL=http://localhost:8080/v1 streamlit run app.py
```
## How it works

1. `make_exam.py` picks 100 test questions that can be checked by running them in SQLite.
2. `make_training.py` prepares 2,000 training and 200 validation examples.
3. LoRA training with MLX changes only 0.2% of the model's weights (1,000 steps, about one hour on an M4 with 16 GB).
4. `make_big_exam.py` picks 500 new questions and skips any used in the first exam or in training.
5. `exam.py`, `fair_score.py` and `compare.py` score the models.

## What I learned

- **Change one thing at a time.** My first baseline ran in Ollama and my trained model in MLX, so I tested the original in MLX too.
- **100 questions are not enough.** The original model got 52% on 100 questions and 61.6% on 500.
- **Exact matching is too strict.** Some correct answers only had different columns, so I added the fair score.

## Known limits

- The data is synthetic, and the databases are small. Real company databases are harder.
- Some correct answers in the dataset are wrong, so no model can reach 100%.
- I trained once, with one group of settings.

## Run it

Needs a Mac with Apple silicon.

```bash
pip install -r requirements.txt
python make_exam.py
python make_training.py
mlx_lm.lora --model mlx-community/Llama-3.2-3B-Instruct-4bit --train --data data --mask-prompt --batch-size 2 --iters 1000 --adapter-path adapters
cp exam.json exam_100.json
python make_big_exam.py
```

Start the model in one terminal:

```bash
mlx_lm.server --model mlx-community/Llama-3.2-3B-Instruct-4bit --adapter-path adapters
```

Test it in another:

```bash
MODEL_URL=http://localhost:8080/v1 python exam.py default_model
python fair_score.py mistakes.json
```

To test the original model, start the server without `--adapter-path adapters`.

## Credits

- Data: [gretelai/synthetic_text_to_sql](https://huggingface.co/datasets/gretelai/synthetic_text_to_sql) (Apache 2.0)
- Model: Llama 3.2 3B Instruct by Meta. Built with Llama.