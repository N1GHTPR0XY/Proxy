import time
import os
import datetime
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from rich.spinner import Spinner
from rich.live import Live
from rich.table import Table
from rich.columns import Columns
from rich.markdown import Markdown

from audio_interface import AudioInterface
from ai_brain import AIBrain
from executor import Executor

console = Console()

BANNER = """
[bold cyan]
 ██████╗ ██████╗  ██████╗ ██╗  ██╗██╗   ██╗
 ██╔══██╗██╔══██╗██╔═══██╗╚██╗██╔╝╚██╗ ██╔╝
 ██████╔╝██████╔╝██║   ██║ ╚███╔╝  ╚████╔╝ 
 ██╔═══╝ ██╔══██╗██║   ██║ ██╔██╗   ╚██╔╝  
 ██║     ██║  ██║╚██████╔╝██╔╝ ██╗   ██║   
 ╚═╝     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝   ╚═╝   
[/bold cyan]
"""

# Actions whose output needs to be fed back into the AI for analysis
FEEDBACK_ACTIONS = [
    "take_screenshot", "get_system_health", "read_file", "list_dir",
    "load_secrets", "get_clipboard", "list_processes", "get_wifi_info",
    "get_datetime", "load_memory", "get_installed_apps", "search_files",
    "run_cmd", "python_script",
]

def main():
    console.clear()
    console.print(BANNER)
    console.print(Panel(
        "[bold white]Personal AI Assistant • Coding Mentor • System Manager • Secret Keeper[/bold white]\n"
        f"[dim]{datetime.datetime.now().strftime('%A, %B %d, %Y • %I:%M %p')}[/dim]",
        border_style="cyan",
        title="[bold green]⚡ ONLINE[/bold green]",
        subtitle="[dim]Say 'goodbye proxy' or type 'exit' to quit[/dim]"
    ))

    # Initialize components
    audio = AudioInterface(voice="en-US-AriaNeural") 
    brain = AIBrain()
    executor = Executor(audio_interface=audio)

    # Start Gemini Session
    if not brain.start_session():
        console.print("[bold red]ERROR: Could not start AI session. Please check your API key in .env[/bold red]")
        audio.speak("I am unable to connect to my brain. Please check the API key.")
        return

    # Startup message
    startup_msg = "Hey! I'm PROXY, your personal assistant. I'm all set and ready to help you with anything."
    console.print(f"\n  [bold magenta]PROXY >[/bold magenta] {startup_msg}")
    audio.speak(startup_msg)

    while True:
        try:
            # 1. Listen for command
            console.print(f"\n[dim]{'─' * 60}[/dim]")
            user_input = audio.listen()
            
            # Fallback to text if audio isn't working or user didn't speak
            if not user_input:
                user_input = Prompt.ask("  [bold green]You >[/bold green]")
                if not user_input.strip():
                    continue

            console.print(f"  [bold green]You >[/bold green] {user_input}")

            if any(kw in user_input.lower() for kw in ["goodbye proxy", "exit proxy", "exit", "quit"]):
                goodbye_msg = "See you later! Take care."
                console.print(f"\n  [bold magenta]PROXY >[/bold magenta] {goodbye_msg}")
                audio.speak(goodbye_msg)
                break

            # 2. Process Loop — allows PROXY to chain multiple internal steps
            image_path = None
            current_prompt = user_input

            for step in range(8):  # Up to 8 chained actions
                with Live(Spinner("dots", text=" Thinking...", style="cyan"), console=console, refresh_per_second=12):
                    response = brain.process_command(current_prompt, image_path=image_path)
                
                message = response.get("message")
                action_type = response.get("action_type")

                # Speak the AI's response message
                if message:
                    console.print(f"\n  [bold magenta]PROXY >[/bold magenta] {message}")
                    audio.speak(message)

                # Execute the action if present
                if action_type and action_type != "none":
                    with Live(Spinner("bouncingBar", text=f" Executing: {action_type}...", style="yellow"), console=console, refresh_per_second=12):
                        success, output = executor.execute_action(response)
                    
                    if success:
                        console.print(f"  [bold yellow]  ✓ System:[/bold yellow] Action '{action_type}' succeeded.")
                        
                        # Handle screenshot specially (needs image path)
                        if action_type == "take_screenshot":
                            image_path = output.replace("__IMAGE_PATH__:", "")
                            current_prompt = "Here is the screenshot you requested. Please analyze it and describe what you see."
                            continue
                        
                        # Feed output back to AI for actions that return data
                        if action_type in FEEDBACK_ACTIONS:
                            # Truncate very long outputs
                            truncated = output[:4000] if len(output) > 4000 else output
                            current_prompt = f"Here is the result of your '{action_type}' action:\n{truncated}\nPlease analyze and respond to the user."
                            image_path = None
                            continue
                    else:
                        console.print(f"  [bold red]  ✗ Error:[/bold red] {output}")
                        current_prompt = f"The action '{action_type}' failed with error: {output}. Please inform the user or try an alternative approach."
                        image_path = None
                        continue
                
                # If no internal loop is required, break out
                break

        except KeyboardInterrupt:
            console.print("\n[bold red]Shutting down by keyboard interrupt...[/bold red]")
            break
        except Exception as e:
            console.print(f"\n  [bold red]System Error:[/bold red] {e}")
            audio.speak("I'm sorry, something went wrong.")
            # Don't break on errors - keep the assistant running
            continue

if __name__ == "__main__":
    main()
