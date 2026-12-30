package com.jxust.grade.common;

/**
 * 业务异常：抛出后由全局异常处理器统一转换为错误响应
 */
public class BizException extends RuntimeException {

    public BizException(String message) {
        super(message);
    }
}
