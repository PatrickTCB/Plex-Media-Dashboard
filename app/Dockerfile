FROM python:3

RUN mkdir /webserver
RUN mkdir /db
RUN apt-get clean && apt-get update && apt-get install -y locales
RUN locale-gen en_US.UTF-8
RUN sed -i -e 's/# en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen
ENV LC_ALL="en_US.UTF-8"
ENV LC_CTYPE="en_US.UTF-8"
RUN dpkg-reconfigure --frontend=noninteractive locales
RUN pip3 install urllib3
RUN pip3 install "fastapi[standard]"
RUN pip3 install requests
RUN pip3 install curlify
RUN pip3 install xmltodict

COPY main.py /webserver/main.py
COPY index1.html /webserver/index1.html
COPY index2.html /webserver/index2.html
COPY lib/ /webserver/lib
COPY conf.toml /webserver/conf.toml

WORKDIR /webserver

EXPOSE 8000

CMD [ "fastapi", "run", "main.py"]