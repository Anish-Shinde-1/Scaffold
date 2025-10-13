from setuptools import setup

setup(
    name="scaffold-cli",
    version="1.0.0",
    author="Anish Shinde",
    author_email="your_email@example.com",
    description="A CLI tool to generate and reverse-engineer directory structures using Emmet-like blueprint expressions.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/Anish-Shinde-1/Scaffold",  
    
    license="GPLv3",
    py_modules=[
        "scaffold",
        "parser",
        "tokenizer",
        "generator",
        "file_tree",
        "directory_parser",
        "template_manager",
    ],

    include_package_data=True,
    python_requires=">=3.8",
    install_requires=[],

    entry_points={
        "console_scripts": [
            "scaffold=scaffold:main",
        ],
    },

    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Topic :: Software Development :: Code Generators",
        "Topic :: Utilities",
    ],
)
