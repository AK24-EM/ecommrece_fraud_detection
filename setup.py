from setuptools import find_packages , setup
import os
from typing import List
def get_requirements()->List[str]:
    requirements_lst:List[str] = []
    try :
        with open('requirements.txt' , 'r') as file:
            lines = file.readlines()
            for line in lines:
                requirements = line.strip()

                if requirements and requirements!= '-e .':
                    requirements_lst.append(requirements)
    except FileNotFoundError:
        print("The requirements file is not found")

    return requirements_lst

print(get_requirements())

setup(
    name = 'Ecommerce_Fraud_Detection',
    version='0.0.1',
    author='Aayush kamble',
    author_email='aayushkamble44@gmail.com',
    packages=find_packages(),
    install_requires=get_requirements()
)