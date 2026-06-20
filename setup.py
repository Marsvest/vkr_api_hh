from setuptools import setup, find_packages


def get_requirements() -> list[str]:
    with open(file="requirements.txt") as f:
        return [
            line.strip()
            for line in f.readlines()
            if line.strip() and not line.startswith("#")
        ]


setup(
    name="api_hh",
    version="1.0.4",
    packages=find_packages(),
    install_requires=get_requirements(),
    author="Personal_info_deleted",
    description="Personal_info_deleted",
    url="Personal_info_deleted",
)
