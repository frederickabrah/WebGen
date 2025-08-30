
from setuptools import setup, find_packages

setup(
    name="webgen",
    version="4.0.0",
    author="SinisterX",
    author_email="",
    description="AI-Powered Web Development & Integration Suite",
    long_description=open('README.md').read(),
    long_description_content_type="text/markdown",
    url="https://github.com/frederickabrah/WebGen",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.6',
    install_requires=[
        'requests',
        'colorama',
        'python-dotenv',
    ],
    entry_points={
        'console_scripts': [
            'webgen = webgen.cli.main:main',
        ],
    },
)
