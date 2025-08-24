import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import subprocess
import os
from pathlib import Path
import threading
from dotenv import load_dotenv


class GitHubPushUtility:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub Push Utility")
        self.root.geometry("800x600")

        # Load environment variables
        load_dotenv()

        # Initialize variables
        self.repo_path = tk.StringVar()
        self.commit_message = tk.StringVar()
        self.branch_name = tk.StringVar(value="main")

        # Set default repo path to current directory
        self.repo_path.set(os.getcwd())

        self.setup_ui()
        self.check_git_status()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Repository path selection
        ttk.Label(main_frame, text="Repository Path:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        path_frame = ttk.Frame(main_frame)
        path_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Entry(path_frame, textvariable=self.repo_path, width=60).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(path_frame, text="Browse", command=self.browse_repo).grid(row=0, column=1, padx=(5, 0))

        # Branch selection
        ttk.Label(main_frame, text="Branch:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        ttk.Entry(main_frame, textvariable=self.branch_name, width=20).grid(row=3, column=0, sticky=tk.W, pady=(0, 10))

        # Commit message
        ttk.Label(main_frame, text="Commit Message:").grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        ttk.Entry(main_frame, textvariable=self.commit_message, width=60).grid(row=5, column=0, columnspan=2,
                                                                               sticky=(tk.W, tk.E), pady=(0, 10))

        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=6, column=0, columnspan=3, pady=10)

        ttk.Button(buttons_frame, text="Git Status", command=self.git_status).grid(row=0, column=0, padx=2)
        ttk.Button(buttons_frame, text="Add All", command=self.git_add_all).grid(row=0, column=1, padx=2)
        ttk.Button(buttons_frame, text="Commit", command=self.git_commit).grid(row=0, column=2, padx=2)
        ttk.Button(buttons_frame, text="Push", command=self.git_push).grid(row=0, column=3, padx=2)
        ttk.Button(buttons_frame, text="Add + Commit + Push", command=self.git_full_push).grid(row=0, column=4, padx=2)

        # Additional buttons
        buttons_frame2 = ttk.Frame(main_frame)
        buttons_frame2.grid(row=7, column=0, columnspan=3, pady=5)

        ttk.Button(buttons_frame2, text="Pull", command=self.git_pull).grid(row=0, column=0, padx=2)
        ttk.Button(buttons_frame2, text="Create Branch", command=self.create_branch).grid(row=0, column=1, padx=2)
        ttk.Button(buttons_frame2, text="Switch Branch", command=self.switch_branch).grid(row=0, column=2, padx=2)
        ttk.Button(buttons_frame2, text="Clear Output", command=self.clear_output).grid(row=0, column=3, padx=2)

        # Output area
        ttk.Label(main_frame, text="Output:").grid(row=8, column=0, sticky=tk.W, pady=(10, 5))
        self.output_text = scrolledtext.ScrolledText(main_frame, width=80, height=20)
        self.output_text.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(9, weight=1)
        path_frame.columnconfigure(0, weight=1)

    def log_output(self, message, is_error=False):
        """Add message to output area"""
        self.output_text.insert(tk.END, f"{message}\n")
        if is_error:
            # Color the error text red (simple approach)
            self.output_text.insert(tk.END, "")
        self.output_text.see(tk.END)
        self.root.update_idletasks()

    def run_git_command(self, command, show_success=True):
        """Run a git command and display output"""
        try:
            os.chdir(self.repo_path.get())
            self.log_output(f"Running: {' '.join(command)}")

            result = subprocess.run(command, capture_output=True, text=True, timeout=30)

            if result.returncode == 0:
                if result.stdout.strip():
                    self.log_output(result.stdout.strip())
                if show_success:
                    self.log_output("✓ Command completed successfully")
            else:
                self.log_output(f"Error (code {result.returncode}): {result.stderr.strip()}", is_error=True)

            return result.returncode == 0
        except subprocess.TimeoutExpired:
            self.log_output("Error: Command timed out", is_error=True)
            return False
        except Exception as e:
            self.log_output(f"Error: {str(e)}", is_error=True)
            return False

    def setup_git_credentials(self):
        """Setup git credentials from environment variables"""
        github_user = os.getenv('GITHUB_USERNAME')
        github_token = os.getenv('GITHUB_TOKEN')

        if github_user and github_token:
            # Set git credentials for this session
            subprocess.run(['git', 'config', 'user.name', github_user], cwd=self.repo_path.get())
            subprocess.run(['git', 'config', 'credential.helper', 'store'], cwd=self.repo_path.get())
            self.log_output(f"✓ Git credentials configured for user: {github_user}")
        else:
            self.log_output("⚠ Warning: GITHUB_USERNAME or GITHUB_TOKEN not found in .env file", is_error=True)

    def browse_repo(self):
        """Browse for repository directory"""
        directory = filedialog.askdirectory(initialdir=self.repo_path.get())
        if directory:
            self.repo_path.set(directory)
            self.check_git_status()

    def check_git_status(self):
        """Check if current directory is a git repository"""
        repo_path = Path(self.repo_path.get())
        if (repo_path / '.git').exists():
            self.log_output(f"✓ Git repository found at: {repo_path}")
        else:
            self.log_output(f"⚠ No git repository found at: {repo_path}", is_error=True)

    def git_status(self):
        """Show git status"""
        self.run_git_command(['git', 'status'])

    def git_add_all(self):
        """Add all changes to staging"""
        self.run_git_command(['git', 'add', '.'])

    def git_commit(self):
        """Commit staged changes"""
        message = self.commit_message.get().strip()
        if not message:
            messagebox.showerror("Error", "Please enter a commit message")
            return

        self.run_git_command(['git', 'commit', '-m', message])

    def git_push(self):
        """Push to remote repository"""
        self.setup_git_credentials()
        branch = self.branch_name.get().strip() or "main"
        self.run_git_command(['git', 'push', 'origin', branch])

    def git_pull(self):
        """Pull from remote repository"""
        branch = self.branch_name.get().strip() or "main"
        self.run_git_command(['git', 'pull', 'origin', branch])

    def git_full_push(self):
        """Add all, commit, and push in one action"""
        message = self.commit_message.get().strip()
        if not message:
            messagebox.showerror("Error", "Please enter a commit message")
            return

        def full_push():
            if self.run_git_command(['git', 'add', '.'], show_success=False):
                if self.run_git_command(['git', 'commit', '-m', message], show_success=False):
                    self.setup_git_credentials()
                    branch = self.branch_name.get().strip() or "main"
                    self.run_git_command(['git', 'push', 'origin', branch])

        # Run in thread to prevent UI freezing
        threading.Thread(target=full_push, daemon=True).start()

    def create_branch(self):
        """Create a new branch"""
        branch = self.branch_name.get().strip()
        if not branch:
            messagebox.showerror("Error", "Please enter a branch name")
            return

        self.run_git_command(['git', 'checkout', '-b', branch])

    def switch_branch(self):
        """Switch to existing branch"""
        branch = self.branch_name.get().strip()
        if not branch:
            messagebox.showerror("Error", "Please enter a branch name")
            return

        self.run_git_command(['git', 'checkout', branch])

    def clear_output(self):
        """Clear the output text area"""
        self.output_text.delete(1.0, tk.END)


def main():
    root = tk.Tk()
    app = GitHubPushUtility(root)
    root.mainloop()


if __name__ == "__main__":
    main()