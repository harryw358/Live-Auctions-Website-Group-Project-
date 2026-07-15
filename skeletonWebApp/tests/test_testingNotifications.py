from app.views import storeNotification
#check store notifications works correctly
def testNotificationStored(app):
    result = storeNotification('outbid', 'name', 1) 
    assert result == "Successfully stored notification for type: outbid, item: name, to user: 1"
