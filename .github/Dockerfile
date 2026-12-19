FROM gentoo/portage:latest AS tree
FROM gentoo/stage3:latest
COPY --from=tree /var/db/repos/gentoo /var/db/repos/gentoo
COPY . /var/db/repos/nordpass-local
WORKDIR /var/db/repos/nordpass-local
CMD ["bash", "scripts/build.sh"]
