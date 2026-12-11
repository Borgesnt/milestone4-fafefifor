#!/bin/bash
set -e
for c in fw isp srv admin docente aluno voz convidado dhcpcli; do docker rm -f $c >/dev/null 2>&1 || true; done
for n in wan v10 v20 v30 v40 v50 v70; do docker network rm $n >/dev/null 2>&1 || true; done

docker network create --internal --subnet 10.0.0.0/24 --gateway 10.0.0.254 wan >/dev/null
docker network create --internal --subnet 10.10.10.0/24 --gateway 10.10.10.254 v10 >/dev/null
docker network create --internal --subnet 10.10.20.0/24 --gateway 10.10.20.254 v20 >/dev/null
docker network create --internal --subnet 10.10.30.0/24 --gateway 10.10.30.254 v30 >/dev/null
docker network create --internal --subnet 10.10.40.0/24 --gateway 10.10.40.254 v40 >/dev/null
docker network create --internal --subnet 10.10.50.0/24 --gateway 10.10.50.254 v50 >/dev/null
docker network create --internal --subnet 10.10.70.0/24 --gateway 10.10.70.254 v70 >/dev/null

docker run -d --name fw --privileged --network wan --ip 10.0.0.2 fw-img >/dev/null
docker network connect --ip 10.10.10.1 v10 fw
docker network connect --ip 10.10.20.1 v20 fw
docker network connect --ip 10.10.30.1 v30 fw
docker network connect --ip 10.10.40.1 v40 fw
docker network connect --ip 10.10.50.1 v50 fw
docker network connect --ip 10.10.70.1 v70 fw

docker run -d --name isp --network wan --ip 10.0.0.1 --cap-add NET_ADMIN host-img >/dev/null
docker run -d --name srv --network v40 --ip 10.10.40.10 --cap-add NET_ADMIN host-img >/dev/null
docker run -d --name admin --network v10 --ip 10.10.10.50 --cap-add NET_ADMIN host-img >/dev/null
docker run -d --name docente --network v20 --ip 10.10.20.50 --cap-add NET_ADMIN host-img >/dev/null
docker run -d --name aluno --network v30 --ip 10.10.30.50 --cap-add NET_ADMIN host-img >/dev/null
docker run -d --name voz --network v50 --ip 10.10.50.50 --cap-add NET_ADMIN host-img >/dev/null
docker run -d --name convidado --network v70 --ip 10.10.70.50 --cap-add NET_ADMIN host-img >/dev/null
docker run -d --name dhcpcli --network v40 --cap-add NET_ADMIN --cap-add NET_RAW host-img >/dev/null

docker cp fw.conf.sh fw:/fw.conf.sh && docker exec fw bash /fw.conf.sh
docker cp srv.conf.sh srv:/srv.conf.sh && docker exec -d srv sh /srv.conf.sh
docker cp isp.conf.sh isp:/isp.conf.sh && docker exec -d isp sh /isp.conf.sh

for c in admin:10.10.10.1 docente:10.10.20.1 aluno:10.10.30.1 voz:10.10.50.1 convidado:10.10.70.1; do
  n=${c%%:*}; gw=${c##*:}
  docker exec $n sh -c "ip route add default via $gw dev eth0 2>&1"
done

echo "=== rotas cliente (aluno) ==="; docker exec aluno ip route
echo "=== rotas srv ==="; docker exec srv ip route
