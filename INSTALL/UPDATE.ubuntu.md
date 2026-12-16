Version update guide for any Ubuntu version (for the release based installation).
=================================================================================
## The update guide is only applicable for the release based installation of the Monarc FrontOffice.
Means based on the installation steps described [here](https://github.com/monarc-project/MonarcAppFO/blob/master/INSTALL/INSTALL.ubuntu2204.md#2-installation-of-monarc).

## It is recommended to perform database or server backup / snapshot before starting the update process.

## Update from 2.14.2 or older to 2.14.3 or newer

MONARC 2.14.3 requires PHP 8.4 (`>=8.4.28 <8.5.0`) and the `publicHost` setting.

1. On Ubuntu 22.04, install PHP 8.4 as described in [INSTALL.ubuntu2204.md, step 1.4](INSTALL.ubuntu2204.md#14-install-php-84-and-dependencies).
   Copy the MONARC settings of step 1.5 from `/etc/php/8.1/apache2/php.ini` to `/etc/php/8.4/apache2/php.ini`. Then switch Apache to PHP 8.4:
   ```bash
   sudo a2dismod php8.1 && sudo a2enmod php8.4 && sudo systemctl restart apache2
   ```
2. Check the common database. The 2.14.3 migration fails if this query does not return `0`:
   ```sql
   SELECT COUNT(*) FROM monarc_common.guides_items WHERE guide_id IS NULL;
   ```
   These rows belong to no guide. Delete them before the update: `DELETE FROM monarc_common.guides_items WHERE guide_id IS NULL;`
3. During the update below, add `publicHost` to the new `config/autoload/local.php`, for example `'publicHost' => 'https://monarc.example.com',`. Without `publicHost`, MONARC sends no password reset e-mail.
4. Check that the Apache virtual host contains `SetEnv APP_DIR /var/lib/monarc/fo`. Without `APP_DIR`, `local.php` uses `/var/www/html/monarc`, so the version is not displayed, and the import folder and the CAPTCHA font point to the wrong directory.

## The upgrade process is the following:

```bash
PATH_TO_MONARC='/var/lib/monarc/fo'
PATH_TO_MONARC_DATA='/var/lib/monarc/fo-data'
MONARC_VERSION=$(curl --silent -H 'Content-Type: application/json' https://api.github.com/repos/monarc-project/MonarcAppFO/releases/latest | jq  -r '.tag_name')
MONARCFO_RELEASE_URL="https://github.com/monarc-project/MonarcAppFO/releases/download/$MONARC_VERSION/MonarcAppFO-$MONARC_VERSION.tar.gz"

# Download a new release:
curl -sL $MONARCFO_RELEASE_URL -o /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL`
# Create the new release directory:
mkdir /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL | sed 's/.tar.gz//'`
# Unarchive the release:
tar -xzf /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL` -C /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL | sed 's/.tar.gz//'`
# Copy existing configuration to the new release (readable only by root and Apache):
install -m 640 -o root -g www-data "$PATH_TO_MONARC/config/autoload/local.php" \
   "/var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL | sed 's/.tar.gz//'`/config/autoload/local.php"
# Copy the files of the new release data directory (for example the CAPTCHA font), then replace this directory with a symlink to the data directory:
cp -a /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL | sed 's/.tar.gz//'`/data/. $PATH_TO_MONARC_DATA/
rm -r /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL | sed 's/.tar.gz//'`/data
ln -s $PATH_TO_MONARC_DATA /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL | sed 's/.tar.gz//'`/data
chown -R www-data:www-data $PATH_TO_MONARC_DATA
# Update the release symlink:
ln -sfn /var/lib/monarc/releases/`basename $MONARCFO_RELEASE_URL | sed 's/.tar.gz//'` $PATH_TO_MONARC
# Migrate the DB:
cd $PATH_TO_MONARC; ./scripts/upgrade-db.sh
# Cleanup the cache directories:
rm -rf $PATH_TO_MONARC_DATA/cache/* $PATH_TO_MONARC_DATA/DoctrineORMModule/Proxy/* $PATH_TO_MONARC_DATA/LazyServices/Proxy/*

# Finally restart the apache service:
sudo systemctl reload apache2
```
