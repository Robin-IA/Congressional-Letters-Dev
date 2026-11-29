import json, sys
data = json.load(open('/Users/robinfay/explorer-checks/mac-read-reader2/b26-3.json'))
i = int(sys.argv[1])
l = data[i]
print("DIGEST:", l['digest'])
print("CONGRESSES:", l['congresses'])
print("POSTINGS:", json.dumps(l['postings'], indent=2))
print("TEXT:")
print(l['text'])
