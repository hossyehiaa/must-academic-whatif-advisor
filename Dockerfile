FROM swipl:latest
WORKDIR /app
COPY server.pl kb.json index.html ./
RUN chmod -R a+rX /app
EXPOSE 10000
CMD ["swipl", "-q", "server.pl"]
