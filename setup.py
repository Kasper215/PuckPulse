from setuptools import setup, find_packages

setup(
    name="PuckPulse",
    version="1.0.0",
    description="Система управления хоккейным клубом",
    author="Danii",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    install_requires=[
        # В данный момент внешние зависимости не требуются, 
        # так как проект использует стандартную библиотеку tkinter
    ],
    entry_points={
        "console_scripts": [
            "puckpulse=main:main",
        ],
    },
    python_requires=">=3.10",
)
