---
expect:
  sourceTrackingId: string
---
📊 Email Status Report

🔍 Source Tracking ID: {{input.sourceTrackingId}}
📬 Status: {
  "sourceTrackingId": "{{input.sourceTrackingId}}",
  "data": {
    "message": {
      "id": "<example-message-id@mail.example.com>",
      "message_deliveries": [
        {
          "recipient": "patient@example.com",
          "status": {
            "deliveryStatus": "delivered",
            "deliveryTime": "Thu, 10 Dec 2026 16:05:42 -0000",
            "openedStatus": "unopened",
            "openedTime": null
          }
        }
      ]
    }
  }
}
