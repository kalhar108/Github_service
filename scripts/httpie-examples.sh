#!/usr/bin/env bash
http POST :8080/issues title="Demo from HTTPie" body="Created via gateway" labels:='["bug"]'
http GET :8080/issues state==open per_page==5 page==1
http GET :8080/issues/1
http PATCH :8080/issues/1 title="Retitled" state="closed"
http POST :8080/issues/1/comments body="Nice work!"
