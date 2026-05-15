

# GuruScript

A custom programming language built using SLY and an LLVM backend.

## Installation

```bash
pip install guruscript

```

### Windows Path Setup

If the `guru` command is not recognized after installation, you need to add Python's scripts directory to your Windows Environment Variables PATH:

1. Copy this path: `C:\Users\Rubina\AppData\Local\Python\pythoncore-3.14-64\Scripts`
2. Press the **Windows Key** and type **"Environment Variables"**.
3. Select **Edit the system environment variables**.
4. Click the **Environment Variables...** button at the bottom right.
5. Under **User variables**, select **Path** and click **Edit**.
6. Click **New** and paste the copied path.
7. Click **OK** on all prompts and restart your terminal.

---

## How to Run

1. Create a file named `test.guru`.
2. Add your code:
```text
print("Hello World From GuruScript!\n");

```


3. Run it using the global CLI command:
```bash
guru test.guru

```


Or run it directly via the Python module if your PATH isn't set up yet:
```bash
python -m guru_cli test.guru


```



```

---

## Basic Syntax

### Printing
Output text to the console using the `print()` function. Every statement must end with a semicolon `;`.

```text
print("Hello World!\n");

```

```


```
