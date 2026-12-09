from django.core.management.base import BaseCommand
from questions.models import Question, AnswerOption


class Command(BaseCommand):
    help = 'Seed original HSK 1 and HSK 2 practice questions'

    def handle(self, *args, **options):
        Question.objects.all().delete()
        hsk1 = [
            ('你喜欢喝什么？', 'Nǐ xǐhuan hē shénme?', 'What do you like to drink?', 'Answer in English: the speaker likes to drink water.', [('water', True), ('rice', False), ('school', False), ('teacher', False)], 'vocabulary'),
            ('他是我的朋友。', 'Tā shì wǒ de péngyǒu.', 'He is my friend.', '朋友 means friend.', [('He is my friend.', True), ('He is my teacher.', False), ('He is at school.', False), ('He has a book.', False)], 'sentence'),
            ('我今天去学校。', 'Wǒ jīntiān qù xuéxiào.', 'I go to school today.', '今天 means today and 学校 means school.', [('I go to school today.', True), ('I ate rice yesterday.', False), ('He likes drinking water.', False), ('Tomorrow is hot.', False)], 'reading'),
            ('你几岁了？', 'Nǐ jǐ suì le?', 'How old are you?', '几岁 asks for a person’s age.', [('How old are you?', True), ('Which month is it?', False), ('Where is Beijing?', False), ('What day is it?', False)], 'grammar'),
            ('这是我的____。', 'Zhè shì wǒ de ____.', 'This is my ____.', '书 means book.', [('book', True), ('to drink', False), ('to go', False), ('today', False)], 'fill'),
            ('水', 'shuǐ', 'water', 'Choose the English meaning.', [('water', True), ('tea', False), ('rice', False), ('milk', False)], 'translation'),
            ('今天 / 我 / 学校 / 去', 'Wǒ jīntiān qù xuéxiào.', 'I go to school today.', 'Time normally precedes location and verb.', [('I go to school today.', True), ('Today school I go.', False), ('Go I today school.', False), ('School today go I.', False)], 'arrangement'),
            ('我们有一个____。', 'Wǒmen yǒu yí ge ____.', 'We have one ____.', '猫 means cat.', [('cat', True), ('hot', False), ('open', False), ('sit', False)], 'fill'),
            ('你明天____来吗？', 'Nǐ míngtiān ____ lái ma?', 'Are you coming tomorrow?', '会 indicates possibility or ability.', [('to be able to come tomorrow', True), ('very tomorrow', False), ('and tomorrow', False), ('at tomorrow', False)], 'grammar'),
            ('我没有电视。', 'Wǒ méiyǒu diànshì.', 'I do not have a television.', '没有 negates possession.', [('I do not have a television.', True), ('I have a television.', False), ('The television is large.', False), ('I am buying a television.', False)], 'sentence'),
        ]
        hsk2 = [
            ('我每天坐公共汽车去公司。', 'Wǒ měitiān zuò gōnggòngqìchē qù gōngsī.', 'I take the bus to work every day.', '坐公共汽车 means take the bus.', [('I take the bus to work every day.', True), ('I ride a bicycle to school.', False), ('I walk home after work.', False), ('I take an airplane tomorrow.', False)], 'sentence'),
            ('他因为下雨没有去。', 'Tā yīnwèi xiàyǔ méiyǒu qù.', 'He did not go because it rained.', '因为 introduces the reason.', [('He did not go because it rained.', True), ('He did not go because it was hot.', False), ('He is busy with work.', False), ('He ate before leaving.', False)], 'grammar'),
            ('请把衣服放在桌子上。', 'Qǐng bǎ yīfu fàng zài zhuōzi shàng.', 'Please put the clothes on the table.', '把 marks the object as disposed in a certain way.', [('Put the clothes on the table.', True), ('Put the table near the clothes.', False), ('Take the clothes outside.', False), ('Clean the table and clothes.', False)], 'grammar'),
            ('你要咖啡还是茶？', 'Nǐ yào kāfēi háishì chá?', 'Do you want coffee or tea?', '还是 is used in alternative questions.', [('Do you want coffee or tea?', True), ('Where is the coffee?', False), ('Would you like milk?', False), ('The tea is very hot.', False)], 'vocabulary'),
            ('虽然天气冷，他还去跑步。', 'Suīrán tiānqì lěng, tā hái qù pǎobù.', 'Although it is cold, he still goes running.', '虽然 introduces a concessive clause.', [('He runs even though the weather is cold.', True), ('He runs because it is hot.', False), ('He stopped running yesterday.', False), ('It will rain tomorrow.', False)], 'reading'),
            ('她比我大两岁。', 'Tā bǐ wǒ dà liǎng suì.', 'She is two years older than me.', '比 is used for comparison.', [('She is two years older than me.', True), ('She is two years younger.', False), ('She is the same age.', False), ('She does not know me.', False)], 'sentence'),
            ('买票在前面。', 'Mǎi piào zài qiánmiàn.', 'Buying tickets is in front.', '前面 means front.', [('The ticket office is in front.', True), ('The ticket office is behind.', False), ('The ticket office is on the left.', False), ('The ticket office is on the right.', False)], 'reading'),
            ('我先吃饭，然后去看电影。', 'Wǒ xiān chīfàn, ránhòu qù kàn diànyǐng.', 'I eat first, then go to a film.', '然后 means then/after that.', [('I eat, then go to watch a film.', True), ('I watch a film, then eat.', False), ('I go to sleep after eating.', False), ('I work before eating.', False)], 'sentence'),
            ('这件衣服太贵了。', 'Zhè jiàn yīfu tài guì le.', 'This piece of clothing is too expensive.', '贵 means expensive.', [('This piece of clothing is too expensive.', True), ('This piece of clothing is very cheap.', False), ('I do not like this clothing.', False), ('This clothing is very beautiful.', False)], 'vocabulary'),
            ('你什么时候有空？', 'Nǐ shénme shíhou yǒu kòng?', 'When are you free?', '什么时候 asks when.', [('When are you free?', True), ('Where are you?', False), ('Who is free?', False), ('What do you have?', False)], 'grammar'),
        ]
        for level, items in [('HSK1', hsk1), ('HSK2', hsk2)]:
            for idx, (prompt, pinyin, translation, explanation, options, category) in enumerate(items, 1):
                question = Question.objects.create(
                    prompt=prompt, pinyin=pinyin, translation=translation,
                    hsk_level=level, syllabus='3.0', category=category,
                    explanation=explanation, source='Original HSK-standard practice',
                )
                for label, (text, correct) in zip('ABCD', options):
                    AnswerOption.objects.create(question=question, label=label, text=text, is_correct=correct)
        self.stdout.write(self.style.SUCCESS('Seeded 20 original practice questions'))
