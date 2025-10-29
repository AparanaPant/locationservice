FROM mongo

COPY init.json /init.json
CMD mongoimport --host mongo --db location --collection province --type json --file /init.json --jsonArray