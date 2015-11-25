from mist.core.config import MONGO_URI
from pymongo import MongoClient
import json
conn = MongoClient(MONGO_URI)
db = conn['mist']
for user in db.users.find():
	if "backends" in user:
		backends = user.pop("backends")
		user["clouds"]= backends
	if "rules" in user:
		print user["rules"]
		for rule in user["rules"]:
			if "backend" in user["rules"][rule]:
				backend=user["rules"][rule].pop("backend")
				user["rules"][rule]["cloud"] = backend
	db.users.save(user)
for capture in db.shell_captures.find():
	if "backend_id" in capture:
		backend_id = capture.pop("backend_id")
		capture["cloud_id"] = backend_id 
		db.shell_captures.save(capture)
for story in db.stories.find():
	if "backend_id" in story:
		backend_id = story.pop("backend_id")
		story["cloud_id"] = backend_id 
		db.stories.save(story)
for tag in db.tags.find():
	if "backend_id" in tag:
		backend_id = tag.pop("backend_id")
		tag["cloud_id"] = backend_id 
		db.tags.save(tag)
for log in db.logging.find():
	_id = log.pop("_id")
	log=json.dumps(log)
	log=log.replace("backend","cloud")
	log=log.replace("Backend","Cloud")
	log=log.replace("BACKEND","CLOUD")
	log=json.loads(log)
	log["_id"]=_id
	db.logging.save(log)