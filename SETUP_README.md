# 1. Install Python 3.12 on macOS

For macOS, I recommend **Homebrew** because it cleanly installs Python separately from Apple/system components. Homebrew currently provides `python@3.12`, with the install command `brew install python@3.12`. ([Homebrew Formulae][2])

## Step 1: Open Terminal

Press:

```bash
Command + Space
```

Type:

```text
Terminal
```

Open it.

## Step 2: Check whether Homebrew is installed

Run:

```bash
brew --version
```

If you see a version number, Homebrew is already installed.

If you get:

```text
command not found: brew
```

install Homebrew first from the official Homebrew site.

## Step 3: Install Python 3.12

Run:

```bash
brew update
brew install python@3.12
```

## Step 4: Verify Python 3.12

Run:

```bash
python3.12 --version
```

Expected output should look like:

```text
Python 3.12.x
```

## Step 5: Verify pip

Run:

```bash
python3.12 -m pip --version
```

## Step 6: Create a project folder

Example:

```bash
mkdir -p ~/Documents/python312-demo
cd ~/Documents/python312-demo
```

## Step 7: Create a virtual environment

Use this:

```bash
python3.12 -m venv .venv
```

## Step 8: Activate the virtual environment

```bash
source .venv/bin/activate
```

Your prompt should now show something like:

```text
(.venv)
```

## Step 9: Upgrade pip inside the virtual environment

```bash
python -m pip install --upgrade pip
```

## Step 10: Test Python

Create a file:

```bash
nano hello.py
```

Add:

```python
print("Hello from Python 3.12 on macOS")
```

Save and run:

```bash
python hello.py
```

---

# 2. Install Python 3.12 on Windows

For Windows, the simplest method is the official Python.org installer. Because Python 3.12 is now in security-only mode, the latest source release is 3.12.13, but **Python 3.12.10** is the last normal - 3.12 installer release from Python.org.

## Step 1: Download Python 3.12 installer

Go to Python.org downloads and choose the **Windows 64-bit installer** for Python **3.12.10**.

Python.org Windows installers are signed by the Python Software Foundation, and you can verify this from the executable file’s digital signatures tab. 

## Step 2: Run the installer

Double-click the downloaded installer.

Crucial: on the first installer screen, check:

```text
Add python.exe to PATH
```

Then click:

```text
Install Now
```

## Step 3: Open Command Prompt or PowerShell

Press:

```text
Windows Key
```

Type:

```text
cmd
```

or:

```text
PowerShell
```

Open it.

## Step 4: Verify Python

Run:

```powershell
python --version
```

or:

```powershell
py -3.12 --version
```

Expected output:

```text
Python 3.12.x
```

Microsoft notes that the `py` launcher can select installed Python versions such as `py -3.12`, and `py --list` can show available versions when Python is installed from Python.org. 

## Step 5: Verify pip

Run:

```powershell
python -m pip --version
```

or:

```powershell
py -3.12 -m pip --version
```

## Step 6: Create a project folder

Example:

```powershell
mkdir C:\python312-demo
cd C:\python312-demo
```

## Step 7: Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

## Step 8: Activate the virtual environment

In PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

In Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

If PowerShell blocks activation, run this once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate again:

```powershell
.venv\Scripts\Activate.ps1
```

## Step 9: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

## Step 10: Test Python

Create a file:

```powershell
notepad hello.py
```

Add:

```python
print("Hello from Python 3.12 on Windows")
```

Run:

```powershell
python hello.py
```

---

# 3. Install Python 3.12 on Linux

Linux depends on the distribution. The key rule is: **do not replace the system Python**. Many Linux tools depend on the OS-managed Python. Python’s own Unix documentation warns that `make install` can overwrite or masquerade as the `python3` binary, and recommends `make altinstall` when building from source. 

## Option A: Ubuntu 24.04 or newer

Ubuntu 24.04 commonly includes Python 3.12.

Check:

```bash
python3.12 --version
```

If installed, you should see:

```text
Python 3.12.x
```

Install venv and pip support:

```bash
sudo apt update
sudo apt install python3.12-venv python3.12-dev python3-pip
```

Create a project:

```bash
mkdir -p ~/python312-demo
cd ~/python312-demo
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Test:

```bash
python --version
```

---

## Option B: Ubuntu 22.04 / older Ubuntu using Deadsnakes PPA

For older Ubuntu versions, Python 3.12 may not be in the default repositories. A common approach is the Deadsnakes PPA.

Run:

```bash
sudo apt update
sudo apt install software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install python3.12 python3.12-venv python3.12-dev
```

Verify:

```bash
python3.12 --version
```

Create a virtual environment:

```bash
mkdir -p ~/python312-demo
cd ~/python312-demo
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

---

## Option C: Linux/macOS using pyenv

`pyenv` is useful when you need multiple Python versions, for example 3.10, 3.11, 3.12, 3.13 side by side. The pyenv documentation shows installing additional versions with `pyenv install <version>` and switching with `pyenv global`, `pyenv local`, or `pyenv shell`. 

### Step 1: Install build dependencies on Ubuntu/Debian

```bash
sudo apt update
sudo apt install -y make build-essential libssl-dev zlib1g-dev \
libbz2-dev libreadline-dev libsqlite3-dev curl git \
libncursesw5-dev xz-utils tk-dev libxml2-dev libxmlsec1-dev \
libffi-dev liblzma-dev
```

### Step 2: Install pyenv

```bash
curl -fsSL https://pyenv.run | bash
```

### Step 3: Add pyenv to shell

For Bash:

```bash
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.bashrc
echo 'command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.bashrc
echo 'eval "$(pyenv init -)"' >> ~/.bashrc
source ~/.bashrc
```

For Zsh:

```bash
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo 'command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init -)"' >> ~/.zshrc
source ~/.zshrc
```

### Step 4: Install Python 3.12

```bash
pyenv install 3.12.13
```

### Step 5: Set Python 3.12 globally or per project

Globally for your user:

```bash
pyenv global 3.12.13
```

Only for one project folder:

```bash
mkdir -p ~/python312-demo
cd ~/python312-demo
pyenv local 3.12.13
```

Verify:

```bash
python --version
```

Expected:

```text
Python 3.12.13
```

---

# 4. Best practice after installation: always use a virtual environment

For real projects, do not install packages directly into the global Python. Use a virtual environment.

Python packaging guidance recommends virtual environments because each environment has its own installation directory and does not share packages with other environments. It also shows the standard commands: `python3 -m venv <DIR>` on Unix/macOS and `py -m venv <DIR>` on Windows. 

## macOS/Linux

```bash
mkdir myproject
cd myproject
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

## Windows

```powershell
mkdir myproject
cd myproject
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

After activation, use:

```bash
python
pip
```

instead of worrying about the full Python path.

---

# 5. Quick verification commands

## macOS

```bash
which python3.12
python3.12 --version
python3.12 -m pip --version
```

## Windows

```powershell
where python
python --version
py --list
py -3.12 --version
py -3.12 -m pip --version
```

## Linux

```bash
which python3.12
python3.12 --version
python3.12 -m pip --version
```

---


