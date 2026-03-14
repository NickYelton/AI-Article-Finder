import csv
import os
import logging
from dotenv import load_dotenv
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem
from ai_article_scraper.spiders.ap_news import ApNewsSpider
from scrapy.mail import MailSender

load_dotenv()
logger = logging.getLogger(__name__)

class AiArticleScraperPipeline:
    def process_item(self, item, spider):
        if isinstance(spider, ApNewsSpider):
            adapter = ItemAdapter(item)
            title = adapter.get("title", "").upper()
            content = adapter.get("content", "").upper()
            if "AI" not in title and "AI" not in content:
                raise DropItem(f"Article does not pertain to AI: {item}")
        return item
    
class CSVOutputPipeline:
    def __init__(self, output_path="/Users/nickyelton/Desktop/Test_folder/output.csv"):
        self.output_path = output_path

    def open_spider(self, spider):
        self.file = open(self.output_path, "w", newline="", encoding="utf-8")
        self.writer = csv.writer(self.file)
        self.writer.writerow(["title", "content"])

    def close_spider(self, spider):
        self.file.close()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.writer.writerow([adapter.get("title", ""), adapter.get("content", "")])
        return item
    
class EmailPipeline:
    @classmethod
    def from_crawler(cls, crawler):
        instance = cls()
        s = crawler.settings
        instance.mailer = MailSender(
            smtphost=s.get("MAIL_HOST"),
            mailfrom=s.get("MAIL_FROM"),
            smtpuser=s.get("MAIL_USER"),
            smtppass=s.get("MAIL_PASSWORD"),
            smtpport=s.getint("MAIL_PORT"),
            smtptls=s.getbool("MAIL_TLS"),
    )
        return instance
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        title = adapter.get("title", "")
        content = adapter.get("content", "")
        subject = f"New AI Article: {title}"
        body = f"Title: {title}\nContent: {content}"
        self.send_email(subject=subject, body=body)
        return item

    def send_email(self, subject, body):
        recipient = os.getenv("RECIPIENT_EMAIL")
        deferred = self.mailer.send(to=[recipient], subject=subject, body=body)
        if deferred:
            deferred.addErrback(lambda failure: logger.error(f"Failed to send email: {failure}"))