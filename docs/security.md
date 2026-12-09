# Sécurité et périmètre

Les opérations de génération, de validation et de chiffrement travaillent sur les clés créées dans la session du laboratoire. L’audit manipule les facteurs que le générateur possède déjà et publie quatre indicateurs de contrôle. Aucun import de clés externes n’est proposé. Les clés privées de référence et les paramètres privés pédagogiques restent en mémoire. Le bouton d’export standard fournit seulement les paramètres publics.

Les paramètres pédagogiques sont volontairement faibles. Leur mise en blocs UTF-8 est un encodage pour l’exercice. Chaque bloc porte un octet sentinelle qui préserve sa longueur et les octets nuls en préfixe. Le RSA entier reste déterministe et dépourvu de protection d’intégrité. La référence emploie RSAES-OAEP avec SHA-256 et MGF1 suivant la bibliothèque Cryptography. [RFC 8017](https://www.rfc-editor.org/info/rfc8017/) · [Documentation Cryptography](https://cryptography.io/en/stable/hazmat/primitives/asymmetric/rsa/)

Pour les usages réels, confier la gestion des clés à une bibliothèque maintenue et suivre les exigences de l’organisation en matière de taille, de cryptopériode et de réponse aux incidents. [NIST SP 800-131A Rev. 2](https://csrc.nist.gov/pubs/sp/800/131/a/r2/final)

Le service écouté sur l’hôte est local par défaut. Compose lance l’application sous un utilisateur non privilégié, sans capacités Linux et avec une racine en lecture seule. Le benchmark échoue explicitement sur les paramètres hors limites. Son budget indique un dépassement mesuré après l’opération.
