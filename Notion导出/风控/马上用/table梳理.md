# table梳理

| 所在库 | 数据表名称 | 数据表名称 | 说明 | 备注 | 匹配条件 | 匹配条件 |  |  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lion_dw_ods | FLUSR_RC_CST_NP_BSC_INFO | 小贷查询主表 | 该表主要包含了申请非车贷客户(小贷、马上用、etc)的基本信息以及最终狮桥分的结果 | 贷前申请 | id | cst_id, crt_tm/处理成日期与cst_id,pay_day | aud_sts_cd in ('2')为审核状态通过 | 用这个表 |
| lion_dw_dwd | dwd_qzzxpt_rc_mod_req_and_resp_result_df

 | 入参&出参结果表 | 包含入参变量及最终输出结果(通过或拒绝)、命中规则等数据owner_name in ('小蜜花有税报','小蜜花无税报')。有个id字段需要注意 | 贷前申请 | rc_cst_id |  | xmListType   和public_nmlist_v1@public_nmlist_v1_res_str
需要cast(rc_cst_id as string) as unique_id | select distinct var_value from
lion_dw_dwd.dwd_qzzxpt_rc_mod_req_and_resp_result_df
where var_key in ('xmListType','public_nmlist_v1@public_nmlist_v1_res_str')
and owner_name in ('小蜜花有税报','小蜜花无税报') |
|  | lion_dw_dwd.dwd_qzzxpt_rc_mod_req_and_resp_result_mi | 按月维度的入参出参表。 |  |  |  |  |  |  |
| lion_dw_dws | dws_csh_loan_rsk_exp_info_df | 小贷敞口明细表 | 记录了支付表维度的放款信息&当前逾期历史逾期情况cst_type_cd=7和'9'为马上用 | 放款 | pay_sch_id | cst_id,pay_day |  |  |
| lion_dw_dwd | dwd_csh_loan_mcr_bill_d_df | 小贷业务还款计划表 | 该表主要包含支付表各期对应的应还款时间，以及应还费用等信息 | 还款 | bill_id |  |  |  |
| lion_dw_dwd | dwd_fl_ovrd_info_df | 逾期明细表 | 该表主要包含支付表逾期的数据，包含出现逾期的期次、应还款时间、逾期金额等信息该表每天更新，即客户逾期未消除则每天增加一条记录注：此表针对连续逾期的支付表，仅包含第一次逾期对应的应还款时间，逾期的期次会更新且此表存在一些问题，如部分支付表已结清，但在结清日期后仍有逾期数据 | 贷后逾期 | pay_sch_id |  |  |  |
| lion_dw_ods | FLUSR_RSK_COMM_REC | 催记数据 | 该表主要包含针对逾期客户催收的记录，包括催收方式、逾期原因、催记详细内容等信息该表以客户为主体，需要通过客户的id关联此表 | 催收 | cst_id |  |  |  |
| lion_dw_ods | flusr_rc_cst_social_rl | 风险控制客户社会关系信息表 |  |  |  |  |  |  |
| 
[1. lion_ds_trun](https://omd.corp.shiqiao.com/databaseSchema/%E6%95%B0%E4%BB%93HIVE.default.lion_ds_trunk)k | **app_wx_lgstc_credit_sch_new_df** | 新版物流小蜜授权信息表 |  |  |  |  |  |  |
| [lion_dw_app](https://omd.corp.shiqiao.com/databaseSchema/%E6%95%B0%E4%BB%93HIVE.default.lion_dw_app) | app_fl_loan_pro_info_df | 融资租赁业务宽表 |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |

提交资料—》初筛—〉通过—》风控模型（额度+税报）

复议客户（1、通过，2、额度提高），白名单分为两种（1、跑一部分风控（不严格的风控）2、任何风控都不跑直接过），正常客户审批名单（降额度），里程贷客户，贷后小蜜花直接过.

bs_cd='PETTYLOAN_RULE' 代表小贷。

如果你取lion_dw_dwd.~~dwd_fl_rc_resp_ext_fld_df~~ 表的话，可以限制bc_cd in ('XMH_NO_TAX','XMH_TAX')

select * from

lion_dw_ods.flusr_rc_cst_social_rl

where dt = '2025-02-10'

and rl_typ_cd = '16'

这个里面的cst_id就是前置征信ID，这个cst_id对应查询主表里的id，入参出参表里的rc_cst_id

pd.merge(merged_all_data,industry,left_on = 'pay_sch_no',right_on = '支付表号')

userlevel02是输出给资方的，没什么用。

# 挂车取数

---

```jsx
#获取挂车样本
sample_sql="""
with rc_cst as -- 查分
(select 
      id
      ,id as unique_id
      ,prd_typ_cd
      ,crt_tm as back_time
      ,cert_no
      ,CASE WHEN rsk_lvl_cd2 = '1' THEN "A级" 
        WHEN rsk_lvl_cd2 = '2' THEN "B级"
        WHEN rsk_lvl_cd2 = '3' THEN "C级"
        WHEN rsk_lvl_cd2 = '4' THEN "AAA级"
        WHEN rsk_lvl_cd2 = '5' THEN "AA级"  
        WHEN rsk_lvl_cd2 = '6' THEN "A+级"
        WHEN rsk_lvl_cd2 = '7' THEN "A-级"
        WHEN rsk_lvl_cd2 = '8' THEN "B+级"
        WHEN rsk_lvl_cd2 = '9' THEN "B-级" 
        WHEN rsk_lvl_cd2 = '10' THEN "C+级" 
        else "其他"  END AS  rsk_lvl_cd2
      -- ,hit_rule
    from
      lion_dw_ods.FLUSR_RC_CST_BSC_INFO
    where
      dt = '2025-06-18'
      and rsk_lvl_cd2 is not null
      and crt_tm >= '2024-06-01'
      -- and crt_tm <= '2024-10-31'
      and prd_typ_cd in ('newTrailer')
      and cst_nm not like "%测试%"  
      and aud_sts_cd in ('2','3')
),

loan as 
(
  SELECT
   rc_cst_bsc_info_id
  ,prj_id
  ,prj_typ_nm
  ,ls_dt_start
  ,substr(ls_dt_start,1,7) as ls_month
  ,max_overdue_day
  ,overdue_day
  ,case when max_overdue_day>5 then 1 else 0 end as ever_5
  ,case when max_overdue_day>15 then 1 else 0 end as ever_15
  ,case when max_overdue_day>30 then 1 else 0 end as ever_30
from 
  (SELECT
    rc_cst_bsc_info_id
    ,cast(prj_id as bigint) as prj_id
    ,prj_typ_nm
    ,min(ls_dt_start) as ls_dt_start
    ,max(max_overdue_day) as max_overdue_day
    ,max(overdue_day) as overdue_day
  FROM
    lion_dw_app.app_fl_loan_rsk_pay_sch_dtl_df
  WHERE
    dt = '2025-06-18'
    -- and cst_typ_nm in ('自然人')
    and pay_sch_no_ws is not null
    and  prj_typ_nm in  ('新车挂车')
    and ls_dt_start >='2024-07-01'
    and ls_dt_start<='2025-02-28'
  group by
    rc_cst_bsc_info_id,
    prj_id,
    prj_typ_nm
)t
),

resp as 
(select 
    cast(rc_cst_id as bigint) as rc_cst_id,
    var_key,
    var_value
    from lion_dw_dwd.dwd_qzzxpt_rc_mod_req_and_resp_result_mi
    where dt >= '2024-06' and dt <= '2025-06'
    and is_del= '0'
    and crt_dt<='2025-06-18'
    and owner_name='新车重卡简版V3'
    and bid='newTrailer'
    and var_key rlike 'rn01_ps_special_list|rh2_other_feature_v1|rh2_loan_feature_v1|rh2_loan_feature_v1|rh2_card_feature_v1|br13_loan_intention_v1'
        

    group by rc_cst_id,
              var_key,
             var_value
)

select * 
from rc_cst  t1 
join loan t2 
    on t1.id=t2.rc_cst_bsc_info_id
left join resp t3 
    on t1.id=t3.rc_cst_id

"""

sample_data = readDataByOnlineImpala(sample_sql)
print(sample_data.shape)
```

```
申请数据源需求
从lion_dw_ods.finance_order_trade_order_financial_quotation中获取order_id,estimate_rent_per_period，is_deleted
其中，order_id为prj_id
从lion_dw_ods.finance_order_trade_order_lease_info中获取order_id，将vehicle_info解析后取prjPrdExt_carStyleName和mainVin。如果不方便可以直接取vehicle_info后续我自己解析也行。其中，order_id为prj_id
将finance_order_trade_order_lease_info left join finance_order_trade_order_financial_quotation 主键是order_id。新建后的表放到risk_model库中。

放款数据源需求
将lion_dw_app.app_fl_rsk_info_all_df的prd_sts_nm,prd_nm,prd_typ_nm,rent_amount加入到risk_model 的 td_ws_corp_data_cd_info中
```

```
表：lion_dw_ods.finance_order_trade_order_financial_quotation
需要字段：order_id,estimate_rent_per_period，is_deleted
表：lion_dw_ods.finance_order_trade_order_lease_info
需要字段：order_id、vehicle_info
表lion_dw_app.app_fl_rsk_info_all_df
需要字段：pay_sch_no,prd_sts_nm,prd_nm,prd_typ_nm,rent_amount
```