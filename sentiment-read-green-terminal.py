#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
import ollama

# กำหนดชื่อโมเดล AI ที่ใช้
MODEL_NAME = "deepseek-r1:1.5b"
# กำหนดชื่อ ROS Topic ที่จะใช้ส่งข้อมูล
TOPIC_NAME = "/box"

def run_sentiment_publisher():
    # 1. เริ่มต้น ROS Node
    rospy.init_node('sentiment_publisher', anonymous=True)
    
    # 2. สร้าง Publisher เพื่อส่งข้อมูลไปยัง Topic
    pub = rospy.Publisher(TOPIC_NAME, String, queue_size=10)
    rospy.loginfo(f"Sentiment Publisher Node เริ่มทำงานแล้ว กำลังส่งข้อมูลไปยัง {TOPIC_NAME}")

    print(f"ยินดีต้อนรับสู่ AI ผู้ช่วยวิเคราะห์ความรู้สึก ({MODEL_NAME})")
    print(f"พิมพ์ประโยคเพื่อวิเคราะห์ (ผลลัพธ์จะถูกส่งไปยัง {TOPIC_NAME})")
    print("พิมพ์ 'exit' เพื่อออกจากโปรแกรม")
    
    # Prompt ที่ออกแบบมาเพื่อให้ได้คำตอบที่สั้นและตรงประเด็น
    prompt_template = """
[System Instructions]
You are an expert in sentiment analysis. Your task is to analyze the sentiment of a sentence and classify it as positive, neutral, or negative.

[Instructions]
- If the sentiment is positive, respond with "green".
- If the sentiment is neutral, respond with "yellow".
- If the sentiment is negative, respond with "red".

[Text to analyze]
{user_input}

[Response Format]
Respond with **only** one word: "green", "yellow", or "red". Do not include any extra text, explanations, or punctuation.
"""
    
    # 3. วนลูปรับค่าจนกว่า ROS จะปิด
    while not rospy.is_shutdown():
        try:
            user_input = input("\nคุณ: ")
            
            if user_input.lower() == "exit":
                print("กำลังออกจากโปรแกรม...")
                break
            
            formatted_prompt = prompt_template.format(user_input=user_input)
            print("AI: กำลังวิเคราะห์...")
            
            # (ใช้ stream=False จะง่ายกว่าถ้าต้องการแค่คำตอบสุดท้าย แต่ใช้แบบเดิมก็ได้ครับ)
            response_stream = ollama.chat(
                model=MODEL_NAME,
                messages=[{'role': 'user', 'content': formatted_prompt}],
                stream=True
            )
            
            full_response = ""
            for chunk in response_stream:
                full_response += chunk['message']['content']
            
            # ดึงคำสุดท้ายของผลลัพธ์ออกมา
            result_word = full_response.strip().split()[-1]
            
            # 4. แสดงผลลัพธ์และ Publish ไปยัง ROS
            print(f"ผลลัพธ์: {result_word}")
            print(f"Publishing '{result_word}' to {TOPIC_NAME}...")
            pub.publish(result_word)

        except EOFError:
            break
        except KeyboardInterrupt:
            break
        except Exception as e:
            rospy.logerr(f"เกิดข้อผิดพลาด: {e}")

    print("ขอบคุณที่ใช้บริการ! แล้วพบกันใหม่ครับ")

if __name__ == "__main__":
    try:
        run_sentiment_publisher()
    except rospy.ROSInterruptException:
        pass
