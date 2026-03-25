"""
command_utils.py — Helper to safely execute shell commands.
"""

import subprocess
import logging

logger = logging.getLogger(__name__)

def run_command(command: list[str], timeout: int = 60) -> bool:
    """
    Safely runs a command-line utility with a timeout.
    Returns True if the command executed successfully (exit code 0), False otherwise.
    """
    cmd_str = " ".join(command)
    logger.info(f"Executing: {cmd_str}")
    
    try:
        # check=False prevents throwing CalledProcessError automatically, we return bool.
        # But we capture output so we can log it on error.
        result = subprocess.run(
            command,
            timeout=timeout,
            capture_output=True,
            text=True,
            check=False
        )
        
        if result.returncode != 0:
            logger.error(f"Command failed with exit code {result.returncode}")
            logger.error(f"STDOUT: {result.stdout}")
            logger.error(f"STDERR: {result.stderr}")
            return False
            
        logger.info("Command completed successfully.")
        return True
        
    except subprocess.TimeoutExpired:
        logger.error(f"Command timed out after {timeout} seconds: {cmd_str}")
        return False
    except FileNotFoundError:
        logger.error(f"Command binary not found: {command[0]}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error executing command: {str(e)}")
        return False
