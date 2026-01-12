"""Setup configuration for MatrixHack Automated Agent"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="matrixhack",
    version="1.0.0",
    author="MatrixHack Team",
    description="Automated agent with superior performance in quality, professionalism, deduction and understanding",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/caiolnishio/matrixhack",
    py_modules=["agent", "config", "utils"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Application Frameworks",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": ["pytest>=7.0", "pytest-cov>=3.0"],
    },
)
