"""Hugging Face Space demo for evalproof. Attest an output, tamper it, watch verify fail."""
import json
import gradio as gr
import evalproof


def do_attest(text):
    try:
        out = json.loads(text)
    except Exception:
        out = {"output": text}
    return json.dumps(evalproof.attest(out), indent=2)


def do_verify(text, receipt_json):
    try:
        out = json.loads(text)
    except Exception:
        out = {"output": text}
    try:
        r = json.loads(receipt_json)
    except Exception:
        return "Attest something first to get a receipt."
    if evalproof.verify(out, r):
        return "VERIFIED. The output recomputes to this receipt, it was not altered."
    return "FAILED. The output does not match the receipt, it was altered."


with gr.Blocks(title="evalproof") as demo:
    gr.Markdown(
        "# evalproof\n"
        "Tamper-evident, independently recomputable receipts for AI outputs.\n\n"
        "1. Attest an output. 2. Change one character. 3. Verify, and watch it fail.\n"
        "The receipt proves the output itself, no trust in whoever produced it."
    )
    inp = gr.Textbox(label="Output (JSON or text)", lines=5,
                     value='{"answer": "42", "model": "gpt-x"}')
    gr.Button("Attest").click(do_attest, inp, gr.Textbox(label="Receipt (share it)", lines=8))
    receipt = gr.Textbox(label="Paste the receipt here to verify against", lines=8)
    gr.Button("Verify output against receipt").click(
        do_verify, [inp, receipt], gr.Textbox(label="Result"))

if __name__ == "__main__":
    demo.launch()
