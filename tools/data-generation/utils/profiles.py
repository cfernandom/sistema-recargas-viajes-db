"""
Profile management utilities

Utilities for loading and managing data generation profiles.
"""

import json
from pathlib import Path
from typing import Dict, Any, List


class ProfileManager:
    """Manager for data generation profiles"""

    def __init__(self, profiles_dir: Path = None):
        """
        Initialize profile manager

        Args:
            profiles_dir: Directory containing profile JSON files
        """
        if profiles_dir is None:
            # Default to profiles directory
            current_file = Path(__file__).resolve()
            self.profiles_dir = current_file.parent.parent / 'profiles'
        else:
            self.profiles_dir = Path(profiles_dir)

    def list_profiles(self) -> List[str]:
        """
        List available profiles

        Returns:
            List of profile names
        """
        if not self.profiles_dir.exists():
            return []

        profiles = []
        for file_path in self.profiles_dir.glob('*.json'):
            profiles.append(file_path.stem)

        return sorted(profiles)

    def load_profile(self, name: str) -> Dict[str, Any]:
        """
        Load a profile by name

        Args:
            name: Name of the profile (without .json extension)

        Returns:
            Profile configuration dictionary

        Raises:
            FileNotFoundError: If profile doesn't exist
            json.JSONDecodeError: If profile is not valid JSON
        """
        profile_path = self.profiles_dir / f"{name}.json"

        if not profile_path.exists():
            available = ', '.join(self.list_profiles())
            raise FileNotFoundError(
                f"Profile '{name}' not found. Available profiles: {available}"
            )

        with open(profile_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_table_config(self, profile_name: str, table_name: str) -> Dict[str, Any]:
        """
        Get configuration for a specific table from a profile

        Args:
            profile_name: Name of the profile
            table_name: Name of the table

        Returns:
            Table configuration dictionary
        """
        profile = self.load_profile(profile_name)
        tables_config = profile.get('tables', {})

        if table_name not in tables_config:
            return {}

        return tables_config[table_name]


# Convenience functions
_default_manager = ProfileManager()


def list_profiles() -> List[str]:
    """List available profiles"""
    return _default_manager.list_profiles()


def load_profile(name: str) -> Dict[str, Any]:
    """Load a profile by name"""
    return _default_manager.load_profile(name)


def get_table_config(profile_name: str, table_name: str) -> Dict[str, Any]:
    """Get configuration for a specific table"""
    return _default_manager.get_table_config(profile_name, table_name)