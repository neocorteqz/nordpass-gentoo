FROM gentoo/portage@sha256:66ce0695c60b0ff739d7de1c2e1f32e87e6b1cd5138809ca07722470887254ce AS tree
FROM gentoo/stage3@sha256:fd13f4ff35f730d90c49ce8f083f8cb1543f1a2701f6c64ca907968e102f6dcf
COPY --from=tree /var/db/repos/gentoo /var/db/repos/gentoo
COPY . /var/db/repos/nordpass-local
WORKDIR /var/db/repos/nordpass-local
CMD ["bash", "scripts/build.sh"]
