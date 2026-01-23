FROM mysql:8.0

RUN microdnf install -y python3 python3-pip && \
    pip3 install faker mysql-connector-python && \
    microdnf clean all
