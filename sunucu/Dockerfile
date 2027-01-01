FROM node:22-alpine
WORKDIR /uygulama
COPY sunucu.js baslangic.json ./
COPY site ./site
RUN mkdir /veri /durum && chown node:node /veri /durum
USER node
ENV VERI=/veri PORT=3000 NODE_ENV=production
VOLUME /veri
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s CMD wget -qO- http://127.0.0.1:3000/saglik || exit 1
CMD ["node", "sunucu.js"]
