# Host tools for android-4.4.4_r1 only. Keep the actual build offline.
FROM ubuntu:14.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C LC_ALL=C JAVA_HOME=/usr/lib/jvm/java-6-openjdk-amd64
RUN printf 'deb http://archive.ubuntu.com/ubuntu trusty main universe\n' >/etc/apt/sources.list \
 && apt-get -o Acquire::Retries=3 update \
 && apt-get install -y --no-install-recommends openjdk-6-jdk make git-core gnupg flex bison \
    gperf build-essential zip unzip curl zlib1g-dev libc6-dev-i386 lib32ncurses5-dev \
    lib32z1-dev lib32readline-gplv2-dev g++-multilib libx11-dev libgl1-mesa-dev \
    libxml2-utils xsltproc python python-markdown bc file rsync gcc-multilib \
 && apt-get clean
ENV PATH=/usr/lib/jvm/java-6-openjdk-amd64/bin:$PATH
WORKDIR /src
