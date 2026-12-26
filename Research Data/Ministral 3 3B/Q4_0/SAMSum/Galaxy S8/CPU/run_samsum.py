import subprocess
import pandas as pd
import re
import os
import time

LLAMA_CLI_PATH = "./bin/llama-cli"
MODEL_PATH = "../../Ministral-3-3B-Instruct-2512-Q4_0.gguf"
DATASET_PATH = "train.csv"
PROMPT_FILE = "temp_prompt.txt"
OUTPUT_FILE = "temp_output.txt"

BATCH_SIZE = 3
COOLDOWN_SECONDS = 60

def format_samsum_prompt(row):
    dialogue = row['dialogue']

    prompt_text = "The following is a conversation between several people.\n\n"
    prompt_text += f"Conversation:\n{dialogue}\n\n"
    prompt_text += "Summarize the conversation in a few concise sentences.\n"
    prompt_text += "Summary:\n"

    return prompt_text

def run_llama_inference(prompt):
    with open(PROMPT_FILE, "w", encoding="utf-8") as f_prompt:
        f_prompt.write(prompt)

    command = [
        LLAMA_CLI_PATH,
        "-m", MODEL_PATH,
        "-f", PROMPT_FILE,
        "-n", "128",
        "-t", "4",
        "-c", "4096",
        "--temp", "0.0",
        "--log-disable"
    ]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f_out:
        subprocess.run(command, stdout=f_out, stderr=subprocess.DEVNULL, text=True, input="/exit\n")

    with open(OUTPUT_FILE, "r", encoding="utf-8") as f_in:
        raw_output = f_in.read()

    return raw_output

def main():
    print(f"Loading SAMSum dataset: {DATASET_PATH}...")

    df = pd.read_csv(DATASET_PATH)
    samsum_test = df.head(7).to_dict('records')

    total_questions = len(samsum_test)
    print(f"Starting staggered SAMSum benchmark on {total_questions} prompts...\n")

    for i, row in enumerate(samsum_test):
        print(f"--- Processing Prompt {i+1}/{total_questions} ---")
        prompt = format_samsum_prompt(row)

        raw_output = run_llama_inference(prompt)

        clean_output = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', raw_output)

        split_phrase = "Summary:\n"
        if split_phrase in clean_output:
            ai_text = clean_output.split(split_phrase)[-1]
        else:
            ai_text = clean_output

        ai_text = ai_text.split("[ Prompt:")[0]
        ai_text = ai_text.split(">")[0]
        ai_text = ai_text.split("/exit")[0]

        generated_summary = ai_text.strip()
        expected_summary = row['summary'].strip()

        print("\nEXPECTED SUMMARY:")
        print(expected_summary)
        print("\nMODEL GENERATED SUMMARY:")
        print(generated_summary)
        print("==================================================\n")

        if (i + 1) % BATCH_SIZE == 0 and (i + 1) != total_questions:
            print(f"[THERMAL CONTROL] Batch of {BATCH_SIZE} complete.")
            print(f"Pausing for {COOLDOWN_SECONDS} seconds to allow passive heat dissipation...")
            time.sleep(COOLDOWN_SECONDS)
            print("Resuming inference...\n")

    if os.path.exists(PROMPT_FILE): os.remove(PROMPT_FILE)
    if os.path.exists(OUTPUT_FILE): os.remove(OUTPUT_FILE)
    print("Benchmark complete!")

if __name__ == "__main__":
    main()
