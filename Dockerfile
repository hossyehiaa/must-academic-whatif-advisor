FROM swipl:latest
WORKDIR /app
COPY server.pl kb.json index.html ./
EXPOSE 10000
CMD ["swipl", "-q", "server.pl"]
