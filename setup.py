import os

from setuptools import setup
from setuptools.command.install_scripts import install_scripts

package_name = "ros2_preflight"


class InstallScripts(install_scripts):
    def finalize_options(self):
        super().finalize_options()
        self.install_dir = os.path.join(os.path.dirname(self.install_dir), "lib", package_name)


setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml", "README.md", "LICENSE"]),
    ],
    install_requires=["setuptools", "PyYAML"],
    zip_safe=True,
    maintainer="Badi Mirzai",
    maintainer_email="badi.mirzai@gmail.com",
    description="Preflight checks for ROS 2 robot configs (URDF/Xacro, ros2_control, params) before you launch.",
    license="Apache-2.0",
    cmdclass={
        "install_scripts": InstallScripts,
    },
    entry_points={
        "console_scripts": [
            "preflight = ros2_preflight.preflight:main",
        ],
    },
)
