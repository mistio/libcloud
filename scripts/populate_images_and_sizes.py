# This script is run for a set of providers and gets all images
# It then adds them on the db, or updates the name if the image exists
# The images are needed for the cost per VM calculation, because EC2
# will return the image id of a VM, and costs are different per image type
# eg linux, mswin, rhel
# This can be updated through the crontab, on a monthly base

import json, time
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
    for ec2_provider in EC2_PROVIDERS:
        try:
            print 'getting image for provider %s' % ec2_provider
            driver = get_driver(ec2_provider)
            conn = driver(EC2_APIKEY, EC2_APISECRET)
            conn.type = ec2_provider
            print 'getting images for %s' % conn.type
            images = conn.list_images()
            print 'got %s images' % len(images)
            save_images(images, conn.type)
            print 'saved %s images on %s' % (len(images), conn.type)
        except Exception as e:
            print e

    for rackspace_region in ['dfw', 'ord', 'iad', 'lon', 'syd', 'hkg']:
        try:
            print 'getting images and sizes for provider rackspace: %s' % rackspace_region
            driver = get_driver(Provider.RACKSPACE)
            conn = driver(RACKSPACE_USER, RACKSPACE_SECRET, region=rackspace_region)
            print 'getting images for rackspace %s' % conn.region
            images = conn.list_images()
            print 'got %s images' % len(images)
            save_images(images, conn.type, region=rackspace_region)
            print 'saved %s images on %s %s' % (len(images), conn.type, conn.region)
            sizes = conn.list_sizes()
            print 'got %s sizes' % len(sizes)
            save_sizes(sizes, conn.type, region=rackspace_region)
        except Exception as e:
            print 'EXCEPTION', e

    for rackspace_region in ['uk', 'us']:
        try:
            print 'getting images and sizes for provider rackspace first gen: %s' % rackspace_region
            driver = get_driver(Provider.RACKSPACE_FIRST_GEN)
            conn = driver(RACKSPACE_USER, RACKSPACE_SECRET, region=rackspace_region)
            print 'getting images for %s' % conn.type
            images = conn.list_images()
            print 'got %s images' % len(images)
            save_images(images, conn.type, region=rackspace_region)
            print 'saved %s images on %s %s' % (len(images), conn.type, conn.region)
            sizes = conn.list_sizes()
            print 'got %s sizes' % len(sizes)
            save_sizes(sizes, conn.type, region=rackspace_region)
        except Exception as e:
            print 'EXCEPTION', e

    try:
        print 'sizes for linode'
        driver = get_driver(Provider.LINODE)
        conn = driver(LINODE_API)
        sizes = conn.list_sizes()
        save_sizes(sizes, conn.type)
    except Exception as e:
            print 'EXCEPTION', e

    try:
        print 'sizes for packet'
        driver = get_driver(Provider.PACKET)
        conn = driver(PACKET_API)
        sizes = conn.list_sizes()
        save_sizes(sizes, conn.type)
    except Exception as e:
            print 'EXCEPTION', e

def save_images(images, provider, region=''):
    "Save cloud images on the db"

    if images and provider:
        # set all images for this provider as deprecated, before re-adding the new images list
        existing = CloudImage.objects.filter(cloud_provider=provider, cloud_region=region)
        print 'setting as deprecated %s images' % existing.count()
        existing.update(set__deprecated=True)

    for image in images:
        os_type = 'linux'
        if provider.startswith('rackspace'):
            os_type = image.extra.get('metadata', {}).get('os_type', 'linux')
        try:
            new = CloudImage.objects.create(image_id=image.id, cloud_provider=provider, name=image.name, os_type=os_type, cloud_region=region, deprecated=False)
            new.save()
        except NotUniqueError:
            existing = CloudImage.objects.get(image_id=image.id, cloud_provider=provider, cloud_region=region)
            existing.name = image.name
            existing.deprecated = False
            existing.save()


def save_sizes(sizes, provider, region=''):
    "Save cloud sizes on the db"

    if sizes and provider:
        # set all sizes for this provider as deprecated, before re-adding the new sizes list
        existing = CloudSize.objects.filter(cloud_provider=provider, cloud_region=region)
        print 'setting as deprecated %s sizes' % existing.count()
        existing.update(set__deprecated=True)

    for size in sizes:
        try:
            new = CloudSize.objects.create(size_id=size.id, cloud_provider=provider, name=size.name, price=json.dumps(size.price), cloud_region=region, deprecated=False)
            new.save()
        except NotUniqueError:
            existing = CloudSize.objects.get(size_id=size.id, cloud_provider=provider, cloud_region=region)
            existing.name = size.name
            existing.deprecated = False
            existing.save()


if __name__ == '__main__':
    start_time = time.time()
    main()
    print "--- This has taken %s seconds ---" % (time.time() - start_time)
