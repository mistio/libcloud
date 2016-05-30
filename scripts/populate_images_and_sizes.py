# This script is run for a set of providers and gets all images
# It then adds them on the db, or updates the name if the image exists
# The images are needed for the cost per VM calculation, because EC2
# will return the image id of a VM, and costs are different per image type
# eg linux, mswin, rhel
# This can be updated through the crontab, on a monthly base


from mist.core.cloud.models import CloudSize, Cloud, CloudImage
from libcloud.compute.providers import get_driver
from libcloud.compute.types import Provider
from mongoengine import NotUniqueError
from mist.io.config import EC2_PROVIDERS

EC2_APIKEY = ''
EC2_APISECRET = ''

RACKSPACE_USER = ''
RACKSPACE_SECRET = ''

LINODE_API = ''
PACKET_API = ''

def main():
    # get ec2 images
    for ec2_provider in EC2_PROVIDERS:
        driver = get_driver(ec2_provider)
        conn = driver(EC2_APIKEY, EC2_APISECRET)
        conn.type = ec2_provider
        print 'getting images for %s' % conn.type
        images = conn.list_images()
        print 'got %s images' % len(images)
        save_images(images, conn.type)
        print 'saved %s images on %s' % (len(images), conn.type)

    for rackspace_provider in (Provider.RACKSPACE_FIRST_GEN, Provider.RACKSPACE):
        driver = get_driver(rackspace_provider)
        conn = driver(RACKSPACE_USER, RACKSPACE_SECRET)
        images = conn.list_images()
        save_images(images, conn.type)
        sizes = conn.list_sizes()
        save_sizes(sizes, conn.type)

    # TODO: make sure that images have the same ids per different Rackspace datacenter

    # TODO: list_sizes for GCE

    driver = get_driver(Provider.LINODE)
    conn = driver(LINODE_API)
    sizes = conn.list_sizes()
    save_sizes(sizes, conn.type)

    driver = get_driver(Provider.PACKET)
    conn = driver(PACKET_API)
    sizes = conn.list_sizes()
    save_sizes(sizes, conn.type)

def save_images(images, provider):
    "Save cloud images on the db"
    for image in images:
        os_type = 'linux'
        if provider.startswith('rackspace'):
            os_type = image.extra.get('metadata', {}).get('os_type', 'linux')
            # TODO: further research how pricing is done on Rackspace and if this is enough
        try:
            new = CloudImage.objects.create(image_id=image.id, cloud_provider=provider, name=image.name, os_type=os_type)
            new.save()
        except NotUniqueError:
            existing = CloudImage.objects.get(image_id=image.id, cloud_provider=provider)
            existing.name = image.name
            existing.save()


def save_sizes(images, provider):
    "Save cloud sizes on the db"
    for size in sizes:
        try:
            new = CloudSize.objects.create(size_id=size.id, cloud_provider=provider, name=size.name, price=size.price)
            new.save()
        except NotUniqueError:
            existing = CloudSize.objects.get(size_id=size.id, cloud_provider=provider)
            existing.name = size.name
            existing.save()


if __name__ == '__main__':
    main()
