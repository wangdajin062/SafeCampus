package com.campus.safety.util;

import com.campus.safety.model.FraudCase;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * 离线/测试数据模拟类
 * 用于在后端未就绪或网络异常时展示
 */
public class MockData {

    public static List<FraudCase> getSampleCases() {
        List<FraudCase> cases = new ArrayList<>();

        cases.add(createCase(1, "“校园贷”注销陷阱",
            "诈骗分子冒充贷款平台客服，以“响应国家政策、注销校园贷账户”为由，诱导学生转账。",
            "近日，某高校学生小李接到自称“京东金融”客服的电话，称其在校期间开通的“校园贷”账户如果不注销将影响个人征信。小李在对方诱导下，从多个借贷平台提取额度并转入所谓的“国家认证安全账户”，共计被骗 3.5 万元。\n\n【防范提醒】\n1. 凡是自称注销校园贷、影响征信的，都是诈骗。\n2. 个人征信由央行征信中心统一管理，任何机构无权擅自修改。",
            "助学贷款", "high", "⚠️"));

        cases.add(createCase(2, "虚假兼职刷单骗局",
            "宣称“足不出户、高额返利”，诱导学生先行垫付资金完成任务。",
            "大一新生小王在群聊中看到“兼职刷单、佣金丰厚”的广告。初次尝试后顺利收到小额返利，随后对方以“大额任务连做”为由要求小王垫付 5000 元，转账后被对方立即拉黑。\n\n【防范提醒】\n所有要求先垫资、交押金的兼职，全部是诈骗！不要贪图小利，因小失大。",
            "兼职刷单", "high", "💰"));

        cases.add(createCase(3, "冒充公检法洗钱调查",
            "称学生名下银行卡涉嫌洗钱，要求将资金转入“安全账户”配合调查。",
            "学生小赵接到自称“上海市公安局”的电话，称其涉嫌一宗特大洗钱案，并向其出示了印有其头像的“逮捕令”。小赵慌乱中按照要求下载了具备投屏功能的 APP，并告知了验证码，卡内学费被洗劫一空。\n\n【防范提醒】\n公检法机关不会通过电话办案，更没有所谓的“安全账户”。凡是要求远程控制屏幕的，都是诈骗。",
            "冒充公检法", "high", "👮"));

        cases.add(createCase(4, "虚假购物及退款诈骗",
            "冒充客服称商品有质量问题要退款，诱导输入银行卡信息和验证码。",
            "小刘接到自称网购平台客服电话，称其购买的化妆品重金属超标需召回，并提供三倍赔偿。小刘点击对方发来的“退款链接”，输入了卡号和验证码，导致卡内余额被扣除。\n\n【防范提醒】\n退款请通过官方交易平台进行，切勿点击陌生链接，验证码绝不能给别人。",
            "虚假购物", "medium", "🛍️"));

        cases.add(createCase(5, "冒充辅导员/同学借钱",
            "通过社交软件称有急事（如住院、手续费）需要借钱。",
            "小陈收到“辅导员”的 QQ 消息，称亲戚住院急需用钱，自己的银行卡暂无法转账，让小陈先垫付 2000 元。小陈因碍于面子未核实身份即转账，后发现辅导员账号被盗。\n\n【防范提醒】\n社交软件涉及钱财往来的，务必通过电话或当面核实对方身份。",
            "其他", "medium", "💬"));

        return cases;
    }

    private static FraudCase createCase(int id, String title, String summary, String content, String cat, String risk, String emoji) {
        FraudCase c = new FraudCase();
        c.id = id;
        c.title = title;
        c.summary = summary;
        c.content = content;
        c.category = cat;
        c.risk_level = risk;
        c.emoji = emoji;
        c.view_count = (int)(Math.random() * 1000 + 500);
        c.like_count = (int)(c.view_count * 0.1);
        c.published_at = "2024-03-20";
        c.tags = Arrays.asList("校园安全", "防骗指南");
        return c;
    }
}
