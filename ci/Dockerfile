# Host tools for android-4.4.4_r1 only. Keep the actual build offline.
FROM ubuntu:14.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C LC_ALL=C JAVA_HOME=/usr/lib/jvm/java-6-openjdk-amd64
# Use matching runtime and development packages from the public Trusty pockets.
# Ignore inherited ESM source fragments for both update and install.
RUN printf 'deb http://archive.ubuntu.com/ubuntu %s main universe\n' \
      trusty trusty-updates trusty-security > /etc/apt/sources.list \
 && printf 'Dir::Etc::SourceParts "-";\n' > /etc/apt/apt.conf.d/99mjk-sources \
 && rm -rf /var/lib/apt/lists/* \
 && apt-get -o Acquire::Retries=3 update \
 && apt-cache policy libc6 libc6-dev zlib1g zlib1g-dev lib32z1-dev openjdk-6-jdk \
 && apt-get install -y --no-install-recommends openjdk-6-jdk make git-core gnupg flex bison \
    gperf build-essential zip unzip curl zlib1g-dev libc6-dev-i386 lib32ncurses5-dev \
    lib32z1-dev lib32readline-gplv2-dev g++-multilib libx11-dev libgl1-mesa-dev \
    libxml2-utils xsltproc python python-markdown bc file rsync gcc-multilib \
 && apt-get check \
 && apt-get clean
ENV PATH=/usr/lib/jvm/java-6-openjdk-amd64/bin:$PATH
WORKDIR /src
