"""Configuração do pacote de avaliação heurística de gamificação."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("requirements.txt", "r", encoding="utf-8") as f:
    requirements = [
        line.split("#", 1)[0].strip()
        for line in f
        if line.split("#", 1)[0].strip()
    ]

setup(
    name="tcc-gamificacao",
    version="1.0.0",
    author="TCC - UNINTER",
    description="Ferramenta de avaliação heurística e revisão sistemática de gamificação em plataformas de ensino de computação",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    package_data={"src.config": ["*.yaml", "*.json"]},
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "tcc-avaliar=src.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Education",
        "License :: Other/Proprietary License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Education",
        "Topic :: Software Development :: Quality Assurance",
    ],
)