Wrist.Hive gift posts in n8n

This is the version of the shop workflow that runs in AutomateJoy. One form takes the gift idea, and a second form shows the three posts and their picture. A date only goes on the calendar after someone has read and approved the posts.

To start the picture helper, open PowerShell in the wristhive-n8n folder and run the commands below. Keep this window open while you use the workflow so your browser can load the gift pictures.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe n8n_picture.py
```

Open n8n in AutomateJoy on the same computer. Start a blank workflow, choose Import from File and select wristhive-workflow.json. In the Gemini Flash Lite node, select your saved Google Gemini credential. If this is your first run, create a credential there with your Google AI Studio key.

Click Execute workflow to open the idea form. Try “Show our bracelets as a gift for a friend. Invite people to visit the shop.” Choose Write drafts to see the LinkedIn post, the X post and the Instagram caption. Each one uses the same gift idea, but X has to stay under 280 characters.

Choose Reject to end the run, or Approve to pick a date and time. The schedule form uses Pakistan time and saves the approved captions in WristHive Calendar under Data tables. Each post has its own row with the caption, the picture link and the time you picked. You can use that row when you post to the shop's account.

The Evaluation results note is just above the first form on the workflow canvas. In the saved Gemini test, all 30 captions from 10 gift ideas passed. In this workflow's evaluation folder, runs.json holds the captions and scores.csv lists the results for each post. The note also links to the full report when the local website is running.
