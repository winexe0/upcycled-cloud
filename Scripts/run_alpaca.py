import subprocess
import re
import os
import time

LLAMA_CLI_PATH = "./bin/llama-cli"
MODEL_PATH = "../../qwen2.5-3b-instruct-q4_k_m.gguf?download=true"
PROMPT_FILE = "temp_prompt.txt"
OUTPUT_FILE = "temp_output.txt"

BATCH_SIZE = 1
COOLDOWN_SECONDS = 180

ALPACA_PROMPTS = [
    "Write a C++ function that takes a reference to a std::string containing markdown formatted text and returns a std::string containing html formatted text.",

    "I am trying to win over a new client for my writing services and skinny brown dog media to as as a ghost writer for their book Unbreakable Confidence. Can you help me write a persuasive proposal that highlights the benefits and value of having a editor/publisher",

    "Why don't people like the many-worlds interpretation of quantum mechanics?",

    "can you please create a python script that outputs a derivative using The Average Rate of Change Formula A(x) = f(b)-f(a) /(b-a) when x is user input",

    "I run a website about merchant navy studies. What are some subniches I should be tackling with my content. Give me the results as a table with the sub niche a number between 1 and 100 to indicate the sub niche popularity."
]

def format_alpaca_prompt(instruction):
    prompt_text = "Below is an instruction that describes a task. Write a response that appropriately completes the request.\n\n"
    prompt_text += f"Instruction:\n{instruction}\n\n"
    prompt_text += "Response:\n"
    return prompt_text

def run_llama_inference(prompt):
    with open(PROMPT_FILE, "w", encoding="utf-8") as f_prompt:
        f_prompt.write(prompt)

    command = [
        LLAMA_CLI_PATH,
        "-m", MODEL_PATH,
        "-f", PROMPT_FILE,
        "-n", "1024",
        "-t", "4",
        "-c", "4096",
        "--temp", "0.1",
        "--log-disable"
    ]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f_out:
        subprocess.run(command, stdout=f_out, stderr=subprocess.DEVNULL, text=True, input="/exit\n")

    with open(OUTPUT_FILE, "r", encoding="utf-8") as f_in:
        raw_output = f_in.read()

    return raw_output

def main():
    total_questions = len(ALPACA_PROMPTS)
    print(f"Starting Single-Fire AlpacaEval benchmark on {total_questions} prompts...\n")
    print(f"WARNING: Strict thermal controls engaged. {COOLDOWN_SECONDS}s cooldown after EVERY prompt.\n")

    for i, instruction in enumerate(ALPACA_PROMPTS):
        print(f"--- Processing Prompt {i+1}/{total_questions} ---")
        prompt = format_alpaca_prompt(instruction)

        raw_output = run_llama_inference(prompt)

        clean_output = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', raw_output)

        split_phrase = "Response:\n"
        if split_phrase in clean_output:
            ai_text = clean_output.split(split_phrase)[-1]
        else:
            ai_text = clean_output

        ai_text = ai_text.split("[ Prompt:")[0]
        ai_text = ai_text.split(">")[0]
        ai_text = ai_text.split("/exit")[0]

        generated_response = ai_text.strip()

        print("\nINSTRUCTION:")
        print(instruction)
        print("\nMODEL GENERATED RESPONSE:")
        print(generated_response)
        print("==================================================\n")

        if (i + 1) != total_questions:
            print(f"[THERMAL CONTROL] Prompt {i+1} complete.")
            print(f"Pausing for {COOLDOWN_SECONDS} seconds to prevent thermal runaway...")
            time.sleep(COOLDOWN_SECONDS)
            print("Resuming inference...\n")

    if os.path.exists(PROMPT_FILE): os.remove(PROMPT_FILE)
    if os.path.exists(OUTPUT_FILE): os.remove(OUTPUT_FILE)
    print("AlpacaEval Benchmark complete!")

if __name__ == "__main__":
    main()
